"""只构建那次运行的看守: 「记录当前线上镜像」及之后的部署类步骤一旦开始或不是 skipped, 立即取消 (先 cancel, 再 force-cancel)。用法: python3 watch_buildonly.py <run id>"""
import subprocess, sys, time
sys.argv, rid = ["x", sys.argv[1]], sys.argv[1]
src = open("run_status.py", encoding="utf-8").read().split("rid = ")[0]; exec(src.replace("__file__", repr(__file__)))
def cancel(why):
    print("⛔", why, "→ 取消", flush=True)
    for k in ("cancel", "force-cancel"): print(k, subprocess.run(["sh", str(G), "POST", f"/repos/bojiang/sdtm-rag/actions/runs/{rid}/{k}"], capture_output=True, text=True).stdout[-200:], flush=True)
    sys.exit(2)
while True:
    r = get(f"/runs/{rid}"); js = get(f"/runs/{rid}/jobs")["jobs"]
    for j in js:
        if j["name"] == "deploy_public" and (j["status"] == "in_progress" or j.get("conclusion") not in (None, "", "skipped")): cancel("deploy_public 开始了")
        for s in j.get("steps") or []:
            if s["name"].startswith(("记录当前线上镜像", "KB 数据对齐检查", "部署", "健康检查")) and (s.get("status") == "in_progress" or s.get("conclusion") not in (None, "", "skipped")): cancel(f"步骤 {s['name']} = {s.get('conclusion') or s.get('status')}")
    if r["status"] == "completed": print("运行结束", r.get("conclusion"), "没有触发取消"); break
    time.sleep(2)
