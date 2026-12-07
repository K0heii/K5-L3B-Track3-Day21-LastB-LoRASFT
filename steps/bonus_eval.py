#!/usr/bin/env python3
"""Bonus · score one extra adapter on the same dev tasks as step 3, without touching step 3's files.

    python steps/bonus_eval.py --adapter adapters/r4 --name r4 --batch 4

Runs only adapted·tool·zero and adapted·sql·few (the base numbers are already in results/compare.json),
writes results/bonus-<name>-*.json and appends one row to results/bonus.md.
"""
import argparse
import json

from _common import ROOT, banner

from labkit import data, evaluate
from labkit.generate import HFBackend

ap = argparse.ArgumentParser()
ap.add_argument("--adapter", required=True)
ap.add_argument("--name", required=True, help="row label, e.g. r4 or lr5e-4")
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--batch", type=int, default=4)
a = ap.parse_args()

dev = [t for t in data.load_tasks() if t["split"] == "dev"]
meta = json.loads((ROOT / a.adapter / "train_meta.json").read_text(encoding="utf-8"))
be = HFBackend(adapter=str(ROOT / a.adapter))
res = {}
for c, mode in (("tool", "zero"), ("sql", "few")):
    banner(f"bonus {a.name} · {c} · {mode}")
    r = evaluate.run(be, [t for t in dev if t["contract"] == c], c, mode=mode, k=a.k, batch_size=a.batch)
    r["name"], r["adapter"], r["train_meta"] = f"bonus-{a.name}-{c}-{mode}", a.adapter, meta
    evaluate.save(r, r["name"])
    res[c] = r

cfg = meta["config"]
out = ROOT / "results" / "bonus.md"
if not out.exists():
    out.write_text("| run | r | α | lr | target | trainable params | train min | tool pass^k | tok/solved | sql pass^k |\n"
                   "|---|---|---|---|---|---|---|---|---|---|\n", encoding="utf-8")
with out.open("a", encoding="utf-8") as f:
    f.write(f"| {a.name} | {cfg['r']} | {cfg['alpha']} | {cfg['lr']} | {cfg['target_modules']} | "
            f"{meta['trainable_params']:,} | {meta['wall_s'] / 60:.1f} | {res['tool']['pass_k']} | "
            f"{res['tool']['tokens_per_solved']} | {res['sql']['pass_k']} |\n")
print(out.read_text(encoding="utf-8"))
