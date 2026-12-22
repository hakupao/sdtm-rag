"""本机复现 (p01_reproduce_output.txt) 与线上返回 (2026-12-10 重抽的 q2 / q5 原始响应) 的 15 个 chunk_id 逐个比对。"""
import json
import re

LIVE = ".work/10_split_and_public/evidence/reaudit_haiku_20261210/live/q%d_resp.json"
out = open(".work/13_retrieval_gaps/evidence/probes/p01_reproduce_output.txt").read()
blocks = {5: out.split("F-2 (audit Q5)")[1].split("F-1 (audit Q2)")[0], 2: out.split("F-1 (audit Q2)")[1]}
for n, blk in blocks.items():
    local = re.findall(r"^\s*\d+\s+L?\s+(\S+#\d+)", blk, re.M)
    live = [x["chunk_id"] for x in json.load(open(LIVE % n))["sources"]]
    print(f"Q{n}: 线上 {len(live)} 块 / 本机 {len(local)} 块; 同序 {live == local}; 同集合 {set(live) == set(local)}")
