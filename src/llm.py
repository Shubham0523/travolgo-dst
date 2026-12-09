"""LLM dialogue state tracker (Gemini via the google-genai SDK).

Design: stateless "full history -> full state". Each user turn sends the whole conversation
so far and asks for the complete current state as JSON. This avoids error propagation from
earlier predictions, at the cost of more input tokens on long dialogues.

Config knobs used in the experiments:
  structured  -> JSON schema with enums (constrained decoding) vs plain "reply with JSON"
  temperature -> None = model default, or e.g. 0.0
  seed        -> fixed sampling seed (best effort on the API side)
  thinking_budget -> None = model default; 0 disables thinking on models that allow it
Every call is cached on disk (results/cache/<config>/<uid>__r<run>.json): reruns are free and an
interrupted run (e.g. a free-tier daily quota) resumes where it stopped.
"""
import asyncio
import json
import os
import random
import re
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

import httpx
from google import genai
from google.genai import types, errors

from data import ROOT, SLOTS

CACHE = ROOT / "results" / "cache"

# USD per 1M tokens (input, output incl. thinking) at PAID-tier list prices, used only to report
# what the run would cost at scale. The free tier itself costs $0. Verify against Google's pricing page.
# gemini-3.5-flash-lite: paid tier Standard, $0.30 in / $2.50 out per 1M tokens. Source: third-party
# price trackers (aitokenusagecalculator.com, aimadetools.com) that agree; Google's pricing page did
# not list this model yet when checked (2026-12-08). Reporting only - it does not change any prediction.
PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50)}

SHORT = [s.split("-", 1)[1] for s in SLOTS]

ENUMS = {
    "area": ["none", "dontcare", "centre", "north", "south", "east", "west"],
    "pricerange": ["none", "dontcare", "cheap", "moderate", "expensive"],
    "type": ["none", "dontcare", "hotel", "guesthouse"],
    "stars": ["none", "dontcare", "0", "1", "2", "3", "4", "5"],
    "parking": ["none", "dontcare", "yes", "no"],
    "internet": ["none", "dontcare", "yes", "no"],
    "bookday": ["none", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
    "bookpeople": ["none"] + [str(i) for i in range(1, 16)],
    "bookstay": ["none"] + [str(i) for i in range(1, 15)],
}


def schema():
    props = {k: ({"type": "string", "enum": ENUMS[k]} if k in ENUMS else {"type": "string"}) for k in SHORT}
    return {"type": "object", "properties": props, "required": SHORT, "additionalProperties": False}


SYSTEM = """You are the dialogue-state tracker of a hotel booking assistant in Cambridge, UK.
Given the conversation so far, output the user's CURRENT hotel constraints as JSON with exactly these keys:
area, pricerange, type, stars, parking, internet, name, bookday, bookpeople, bookstay.

Value rules
- area: centre | north | south | east | west
- pricerange: cheap | moderate | expensive
- type: hotel | guesthouse. Set it only when the user expresses a preference for that kind of place.
- stars: a digit 0-5
- parking / internet: "yes" if the user wants it (e.g. "free parking", "wifi"), "no" if they say they do not need it.
- name: the specific hotel, lowercase. Set it when the user names a hotel, or picks/books a hotel the assistant proposed,
  or the assistant confirms a booking at a hotel.
- bookday: the arrival weekday, lowercase. bookpeople: number of guests. bookstay: number of nights. Digits only.
- "dontcare": the user explicitly says they have no preference for that slot (including answering the
  assistant's question with "doesn't matter", "any", "no preference").
- "none": the user has not expressed a constraint for this slot. Do not guess, do not copy facts the assistant
  merely mentioned unless the user adopts them.
- Keep earlier constraints unless the user changes them; the latest user preference wins.

Example
USER: Can you find me a guesthouse with free parking?
SYSTEM: It looks like I have several. Do you prefer a certain price range?
USER: No, but I'm looking for something with at least two stars.
-> {"area":"none","pricerange":"none","type":"guesthouse","stars":"2","parking":"yes","internet":"none","name":"none","bookday":"none","bookpeople":"none","bookstay":"none"}
SYSTEM: We have several 4 star ones. Do you wish to stay in a certain part of town?
USER: The location doesn't matter. There are 8 of us arriving on Saturday.
-> {"area":"dontcare","pricerange":"none","type":"guesthouse","stars":"2","parking":"yes","internet":"none","name":"none","bookday":"saturday","bookpeople":"8","bookstay":"none"}
SYSTEM: I recommend the Acorn Guest House. How many nights?
USER: 5 nights please, book it.
-> {"area":"dontcare","pricerange":"none","type":"guesthouse","stars":"2","parking":"yes","internet":"none","name":"acorn guest house","bookday":"saturday","bookpeople":"8","bookstay":"5"}
"""

PLAIN_SUFFIX = "\nReply with the JSON object only, no other text."


@dataclass(frozen=True)
class Config:
    name: str
    provider: str = os.environ.get("DST_PROVIDER", "gemini")   # "gemini" | "ollama"
    model: str = os.environ.get("DST_MODEL", "gemini-3.5-flash-lite")
    structured: bool = True
    temperature: Optional[float] = None
    seed: Optional[int] = None
    thinking_budget: Optional[int] = None


def model_tag(cfg):
    return f"{cfg.provider}_{re.sub(r'[^A-Za-z0-9.]+', '-', cfg.model)}"


def render(history):
    return "\n".join(f"{'USER' if sp == 'USER' else 'SYSTEM'}: {u}" for sp, u in history)


def to_state(obj):
    st = {}
    for k in SHORT:
        v = obj.get(k)
        if v is None:
            continue
        v = str(v).strip().lower()
        if v and v != "none":
            st[f"hotel-{k}"] = v
    return st


def parse_json(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        raise ValueError("no JSON in reply")
    return json.loads(m.group(0))


def make_client():
    # The cloud environment's proxy injects the real key into the x-goog-api-key header,
    # so a placeholder is enough here. Locally, set GEMINI_API_KEY.
    return genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "proxy-injected"))


class RateLimiter:
    """Simple async limiter: at most `rpm` request starts per rolling minute."""

    def __init__(self, rpm):
        self.rpm, self.stamps, self.lock = rpm, [], asyncio.Lock()

    async def wait(self):
        while True:
            async with self.lock:
                now = time.monotonic()
                self.stamps = [t for t in self.stamps if now - t < 60]
                if len(self.stamps) < self.rpm:
                    self.stamps.append(now)
                    return
                delay = 60 - (now - self.stamps[0]) + 0.05
            await asyncio.sleep(delay)


class QuotaExhausted(Exception):
    pass


class LLMTracker:
    def __init__(self, cfg: Config, concurrency=4, rpm=10):
        self.cfg = cfg
        self.client = make_client() if cfg.provider == "gemini" else None
        if cfg.provider == "ollama":       # a Mac serves one request at a time efficiently
            concurrency, rpm = 1, 100000
        self.sem = asyncio.Semaphore(concurrency)
        self.limiter = RateLimiter(rpm)
        self.dir = CACHE / model_tag(cfg) / cfg.name
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / "config.json").write_text(json.dumps(asdict(cfg), indent=1))

    def _path(self, uid, run):
        return self.dir / f"{uid.replace('#', '_')}__r{run}.json"

    def cached(self, uid, run):
        p = self._path(uid, run)
        return json.loads(p.read_text()) if p.exists() else None

    def _gen_config(self):
        c = self.cfg
        kw = dict(system_instruction=SYSTEM + ("" if c.structured else PLAIN_SUFFIX))
        if c.structured:
            kw.update(response_mime_type="application/json", response_json_schema=schema())
        if c.temperature is not None:
            kw["temperature"] = c.temperature
        if c.seed is not None:
            kw["seed"] = c.seed
        if c.thinking_budget is not None:
            kw["thinking_config"] = types.ThinkingConfig(thinking_budget=c.thinking_budget)
        return types.GenerateContentConfig(**kw)

    async def _call_ollama(self, contents):
        """Local model via Ollama's native /api/chat (OLLAMA_HOST, default localhost:11434)."""
        c = self.cfg
        body = {"model": c.model, "stream": False, "think": False,
                "messages": [{"role": "system", "content": SYSTEM + ("" if c.structured else PLAIN_SUFFIX)},
                             {"role": "user", "content": contents}],
                "options": {"num_ctx": 8192}}
        if c.structured:
            body["format"] = schema()
        if c.temperature is not None:
            body["options"]["temperature"] = c.temperature
        if c.seed is not None:
            body["options"]["seed"] = c.seed
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        if not host.startswith("http"):
            host = "http://" + host
        async with httpx.AsyncClient(timeout=600) as cl:
            t0 = time.perf_counter()
            r = await cl.post(f"{host}/api/chat", json=body)
            if r.status_code == 400 and "think" in r.text:   # model without a thinking switch
                body.pop("think")
                r = await cl.post(f"{host}/api/chat", json=body)
            r.raise_for_status()
            return r.json(), time.perf_counter() - t0

    async def _call(self, contents):
        backoff = 5.0
        for attempt in range(8):
            await self.limiter.wait()
            try:
                t0 = time.perf_counter()
                resp = await self.client.aio.models.generate_content(
                    model=self.cfg.model, contents=contents, config=self._gen_config())
                return resp, time.perf_counter() - t0
            except errors.APIError as e:
                msg = str(e)
                if e.code == 429 and ("PerDay" in msg or "per day" in msg.lower()):
                    raise QuotaExhausted(msg[:300])
                if e.code in (429, 500, 503, 504) and attempt < 7:
                    m = re.search(r"retry in ([\d.]+)s|'retryDelay': '(\d+)s'", msg)
                    wait = float(next(g for g in m.groups() if g)) if m else backoff
                    await asyncio.sleep(wait + random.random())
                    backoff = min(backoff * 2, 120)
                    continue
                raise

    async def predict(self, turn, run=0):
        hit = self.cached(turn.uid, run)
        if hit:
            return hit
        prompt = "Conversation so far:\n" + render(turn.history)
        async with self.sem:
            if self.cfg.provider == "ollama":
                resp, latency = await self._call_ollama(prompt)
            else:
                resp, latency = await self._call(prompt)
        if self.cfg.provider == "ollama":
            text = resp.get("message", {}).get("content", "")
            tin, tout, think = resp.get("prompt_eval_count", 0), resp.get("eval_count", 0), 0
            finish, model = resp.get("done_reason"), self.cfg.model
        else:
            text = resp.text or ""
            u = resp.usage_metadata
            tin = u.prompt_token_count or 0
            think = u.thoughts_token_count or 0
            tout = (u.candidates_token_count or 0) + think
            finish = str(resp.candidates[0].finish_reason) if resp.candidates else None
            model = resp.model_version or self.cfg.model
        err = None
        try:
            state = to_state(parse_json(text))
        except Exception as e:  # parse failure -> empty state, recorded
            state, err = {}, f"{type(e).__name__}: {e}"
        pin, pout = PRICES.get(self.cfg.model, (0.0, 0.0))
        rec = {"uid": turn.uid, "run": run, "state": state, "raw": text, "error": err,
               "latency_s": latency, "input_tokens": tin, "output_tokens": tout,
               "thinking_tokens": think,
               "cost_usd_paid_rates": (tin * pin + tout * pout) / 1e6,
               "finish_reason": finish, "model": model}
        self._path(turn.uid, run).write_text(json.dumps(rec))
        return rec

    async def run_many(self, turns, runs=(0,)):
        todo = [(t, r) for r in runs for t in turns if not self._path(t.uid, r).exists()]
        print(f"[{self.cfg.name}] {len(todo)} calls to make ({len(turns) * len(runs) - len(todo)} cached)", flush=True)
        done = 0

        async def one(t, r):
            nonlocal done
            await self.predict(t, r)
            done += 1
            if done % 25 == 0:
                print(f"  [{self.cfg.name}] {done}/{len(todo)}", flush=True)

        tasks = [asyncio.create_task(one(t, r)) for t, r in todo]
        try:
            await asyncio.gather(*tasks)
        except QuotaExhausted as e:
            for x in tasks:
                x.cancel()
            print(f"[{self.cfg.name}] daily quota exhausted, stopping. Rerun later to resume.\n  {e}")
            return False
        return True

    def load(self, turns, run=0):
        """uid -> record, for whatever is cached."""
        out = {}
        for t in turns:
            r = self.cached(t.uid, run)
            if r:
                out[t.uid] = r
        return out


CONFIGS = {
    # naive prompting: "reply with JSON", model-default sampling
    "plain": Config("plain", structured=False),
    # main LLM approach (Part 1) = mitigation 1: schema-constrained decoding with enums
    "main": Config("main"),
    # mitigation 2: schema + temperature 0 + fixed seed
    "temp0": Config("temp0", temperature=0.0, seed=42),
}
