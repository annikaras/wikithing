#!/usr/bin/env python3
"""
Build the race-mode files from an existing app/data folder (made by
build_corpus.py). No need to re-read the ZIM.

    pip3 install scipy numpy
    python3 tools/build_game.py app/data

Writes:
  app/data/titles.js   - every article title, by id
  app/data/puzzles.js  - verified start -> target puzzles per difficulty,
                         each with its shortest number of clicks (par) and
                         one shortest route
"""
import argparse
import base64
import glob
import json
import os
import random
import re
import sys
import time
import zlib

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

LINK = re.compile(r'<a data-i="(\d+)"')
SHARD = re.compile(r"^WIKI_SHARD\((\d+),(.*)\);\s*$", re.S)

# Difficulty = shortest number of clicks between start and target.
TIERS = [("easy", 2, 2), ("medium", 3, 3), ("hard", 4, 6)]


def load(data_dir):
    man_txt = open(os.path.join(data_dir, "manifest.js"), encoding="utf-8").read()
    man = json.loads(man_txt[man_txt.index("{"): man_txt.rindex("}") + 1])
    n, size = man["count"], man["shardSize"]
    compressed = man.get("enc") == "deflate-base64"
    titles = [None] * n
    src, dst = [], []
    for path in sorted(glob.glob(os.path.join(data_dir, "s*.js"))):
        m = SHARD.match(open(path, encoding="utf-8").read())
        s = int(m.group(1))
        for k, (title, body) in enumerate(json.loads(m.group(2))):
            i = s * size + k
            titles[i] = title
            if compressed:
                body = zlib.decompress(base64.b64decode(body), -15).decode("utf-8")
            outs = {int(t) for t in LINK.findall(body)}
            outs.discard(i)
            src.extend([i] * len(outs))
            dst.extend(outs)
    return man, titles, np.array(src, dtype=np.int32), np.array(dst, dtype=np.int32)


def route(pred_row, start, target):
    path = [target]
    while path[-1] != start:
        p = pred_row[path[-1]]
        if p < 0:
            return None
        path.append(int(p))
    return path[::-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", help="the app/data folder")
    ap.add_argument("--per-tier", type=int, default=1000)
    ap.add_argument("--min-links", type=int, default=8, help="start articles need at least this many links out")
    ap.add_argument("--min-in", type=int, default=3, help="targets need at least this many links pointing in")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    t0 = time.time()

    man, titles, src, dst = load(args.data)
    n = len(titles)
    print(f"{n} articles, {len(src)} links ({time.time()-t0:.0f}s)", file=sys.stderr)
    g = csr_matrix((np.ones(len(src), dtype=np.int8), (src, dst)), shape=(n, n))
    outdeg = np.diff(g.indptr)
    indeg = np.bincount(dst, minlength=n)
    # Targets must be reachable in practice: at least a few links pointing in.
    ok_target = indeg >= args.min_in
    starts = [i for i in range(n) if outdeg[i] >= args.min_links]
    rng.shuffle(starts)

    puzzles = {name: [] for name, _, _ in TIERS}
    seen = set()
    batch = 64
    for b in range(0, len(starts), batch):
        if all(len(puzzles[t]) >= args.per_tier for t in puzzles):
            break
        idx = starts[b:b + batch]
        dist, pred = shortest_path(g, method="D", directed=True, unweighted=True,
                                   indices=idx, return_predecessors=True)
        for row, s in enumerate(idx):
            d = dist[row]
            for name, lo, hi in TIERS:
                if len(puzzles[name]) >= args.per_tier:
                    continue
                cand = np.nonzero((d >= lo) & (d <= hi) & np.isfinite(d) & ok_target)[0]
                if not len(cand):
                    continue
                if name == "hard":  # favour the longest routes this start allows
                    far = cand[d[cand] == d[cand].max()]
                    cand = far if len(far) else cand
                t = int(cand[rng.randrange(len(cand))])
                if (s, t) in seen:
                    continue
                p = route(pred[row], s, t)
                if not p:
                    continue
                seen.add((s, t))
                puzzles[name].append([s, t, len(p) - 1, p])
        done = {k: len(v) for k, v in puzzles.items()}
        print(f"  {min(b + batch, len(starts))} starts searched: {done} ({time.time()-t0:.0f}s)", file=sys.stderr)

    with open(os.path.join(args.data, "titles.js"), "w", encoding="utf-8") as f:
        f.write("WIKI_TITLES=" + json.dumps(titles, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(os.path.join(args.data, "puzzles.js"), "w", encoding="utf-8") as f:
        f.write("WIKI_PUZZLES=" + json.dumps(puzzles, separators=(",", ":")) + ";\n")

    for name, lo, hi in TIERS:
        ps = puzzles[name]
        pars = sorted({p[2] for p in ps})
        print(f"{name}: {len(ps)} puzzles, par {pars}", file=sys.stderr)
    print(f"Done in {time.time()-t0:.0f}s → titles.js, puzzles.js", file=sys.stderr)


if __name__ == "__main__":
    main()
