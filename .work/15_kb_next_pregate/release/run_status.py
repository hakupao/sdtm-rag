"""看一次运行的状态与步骤 (只读)。用法: python3 run_status.py <run id> [wait=秒] ; 凭据经 13 的 gitea.sh。有 wait 时每 5 秒看一次, 只打印变化, 运行结束即退出。"""
import json, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; G = H.parents[1] / "13_retrieval_gaps/evidence/deploy/gitea.sh"
def get(p):
    t = subprocess.run(["sh", str(G), "GET", "/repos/bojiang/sdtm-rag/actions" + p], capture_output=True, text=True, cwd=H).stdout
    return json.loads(t[:t.rindex("HTTP")])
rid = sys.argv[1]; end = time.time() + int(sys.argv[2]) if len(sys.argv) > 2 else 0; last = None
while True:
    r = get(f"/runs/{rid}"); js = get(f"/runs/{rid}/jobs")["jobs"]
    now = [f"run {rid} {r['path']} {r['event']} {r['head_sha'][:7]} {r['status']} {r.get('conclusion')}"] + [
        f"  job {j['id']} {j['name']} {j['status']} {j.get('conclusion')} {j.get('started_at')} → {j.get('completed_at')}: " + "; ".join(f"{s['name']}={s.get('conclusion') or s.get('status')}" for s in (j.get('steps') or [])) for j in js]
    if now != last: print(time.strftime("%H:%M:%SZ", time.gmtime()), "\n".join(now), flush=True); last = now
    if r["status"] == "completed" or time.time() >= end: break
    time.sleep(5)
