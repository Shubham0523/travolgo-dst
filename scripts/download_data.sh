#!/usr/bin/env bash
# Downloads the MultiWOZ 2.2 test split + hotel DB from the official repo.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
BASE=https://raw.githubusercontent.com/budzianowski/multiwoz/master
for f in dialogues_001.json dialogues_002.json; do
  curl -sSfL -o data/raw/$f $BASE/data/MultiWOZ_2.2/test/$f
done
mkdir -p data/raw/dev
for f in dialogues_001.json dialogues_002.json; do
  curl -sSfL -o data/raw/dev/$f $BASE/data/MultiWOZ_2.2/dev/$f
done
curl -sSfL -o data/raw/hotel_db.json $BASE/db/hotel_db.json
echo "done"
