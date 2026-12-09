"""Insert the latest result tables into REPORT.md and README.md (idempotent).

Blocks between <!--KEY--> and <!--/KEY--> are replaced; a bare <!--KEY--> marker gets a block added.
"""
import glob
import json
import re

from data import ROOT
from run_eval import to_md

RES = ROOT / "results"


def put(text, key, body):
    block = f"<!--{key}-->\n{body}\n<!--/{key}-->"
    pat = re.compile(rf"<!--{key}-->.*?<!--/{key}-->", re.S)
    if pat.search(text):
        return pat.sub(lambda _: block, text)
    return text.replace(f"<!--{key}-->", block)


def main():
    rows, seen = [], set()
    for f in sorted(glob.glob(str(RES / "part1_*.json"))):
        for r in json.load(open(f)):
            if r["system"] not in seen:
                seen.add(r["system"])
                rows.append(r)
    rows.sort(key=lambda r: (r["system"] != "rules", r["system"]))
    p1 = to_md(rows) if rows else "_pending_"
    p1 += ("\n\nLatency for the LLMs is wall-clock per call (Gemini: free-tier API over the internet; Ollama: "
           "local, one request at a time). $/turn is at paid list prices where known; the free tier and the "
           "local model cost $0. Gemini $/turn uses gemini-3.5-flash-lite paid Standard rates of $0.30 / $2.50 per "
           "1M input / output tokens (output includes thinking), taken from third-party price trackers because "
           "Google's pricing page did not list the model yet (checked 2026-12-08). gemini-2.5-flash, the model "
           "first planned, is no longer served to new API keys.")
    p2 = "\n\n".join(open(f).read().strip() for f in sorted(glob.glob(str(RES / "part2_*.md")))) or "_pending_"
    if not glob.glob(str(RES / "part2_gemini*.md")):
        p2 += ("\n\nPart 2 reliability was run on the local model only. Gemini's free tier allows 500 requests "
               "per model per day, which covers Part 1 (399 calls) but not the ~3,000 calls of the "
               "5-run reliability study.")

    summ = ["| System | JGA | Mean slot acc | Latency p50 |", "|---|---|---|---|"]
    for r in rows:
        summ.append(f"| {r['system']} | {r['jga']:.1%} | {r['mean_slot_acc']:.1%} | {r['latency_ms_p50']:.1f} ms |")
    summary = "\n".join(summ)

    rep = (ROOT / "REPORT.md").read_text()
    rep = put(rep, "P1", p1)
    rep = put(rep, "P2", p2)
    (ROOT / "REPORT.md").write_text(rep)
    rd = (ROOT / "README.md").read_text()
    (ROOT / "README.md").write_text(put(rd, "SUMMARY", summary))
    print(summary)


if __name__ == "__main__":
    main()
