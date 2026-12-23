"""从外面 (本机, 经 Cloudflare) 每秒探一次公开站 /api/health, 量打不开的时长。用法: python3 probe_ext.py <秒数> <日志文件>
每行: 发出请求的 UTC 时刻 | 状态码 | 耗时秒。每秒发一次, 不等上一次回来 (每次最多等 5 秒)。000 = 没连上或超时。写完一行就落盘。"""
import concurrent.futures as cf, datetime, random, subprocess, sys, threading, time
secs, path = int(sys.argv[1]), sys.argv[2]
lock = threading.Lock()
def one(out):
    t = datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S.%f")[:-3]
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{time_total}", "--max-time", "5",
                        f"https://sdtm.bojiang.org/api/health?p={random.randrange(10**9)}"], capture_output=True, text=True).stdout
    with lock:
        out.write(f"{t} {r}\n"); out.flush()
with open(path, "a") as out, cf.ThreadPoolExecutor(8) as ex:
    t0 = time.monotonic()
    for i in range(secs):
        time.sleep(max(0, t0 + i - time.monotonic())); ex.submit(one, out)
