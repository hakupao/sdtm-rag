"""在一个代码目录里跑 `python -m <模块> <参数…>` (或 .py 脚本)。
只从主仓 .env 取 OPENAI_API_KEY (给 --answer 时再加 ANTHROPIC_API_KEY), 经环境变量交给子进程; 不打印、不写文件、不上命令行。
子进程环境里先清掉全部 SDTM_RAG_*, 所以用的是代码里的生产默认值; --public 加公开档的设置。
用法: .venv/bin/python launch.py <主仓 .env> <代码目录名> [--public] [--answer] -- <模块或脚本> <参数…>"""
import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

W = Path.cwd() / ".cache" / "kbnext"
i = sys.argv.index("--")
envf, name, flags, cmd = sys.argv[1], sys.argv[2], sys.argv[3:i], sys.argv[i + 1:]
assert set(flags) <= {"--public", "--answer"}, flags
root = (W / "roots" / name).resolve(strict=True)
vals = dotenv_values(envf)
env = {k: v for k, v in os.environ.items() if not k.upper().startswith("SDTM_RAG_") and not k.endswith("_API_KEY")}
env.update(LITELLM_MODE="PRODUCTION", PYTHONDONTWRITEBYTECODE="1", OPENAI_API_KEY=vals["OPENAI_API_KEY"])
if "--answer" in flags:
    env["ANTHROPIC_API_KEY"] = vals["ANTHROPIC_API_KEY"]
if "--public" in flags:
    m = "anthropic/claude-haiku-5-5"
    env.update(SDTM_RAG_INSTANCE="public", SDTM_RAG_WEB_SEARCH_ENABLED="false", SDTM_RAG_VISITOR_SECRET="local-pregate-only-not-a-secret",
               SDTM_RAG_QUOTA_TRUSTED_PROXIES="127.0.0.2",
               SDTM_RAG_SELECTABLE_MODELS=json.dumps([{"id": "haiku-5-5", "label": "Claude Haiku 5.5", "model": m, "verified": False, "max_output_tokens": 16000}]))
    for t in ("DEFAULT", "HARD", "LIGHT", "FALLBACK"):
        env[f"SDTM_RAG_{t}_MODEL"], env[f"SDTM_RAG_{t}_MAX_OUTPUT_TOKENS"] = m, "16000"
CHECK = ("import json,server,sys;from pathlib import Path;from server.config import settings as s;import scripts.ingest as g;"
         "r=Path.cwd().resolve();w=r.parents[1];"
         "ps=[Path(server.__file__),s.chroma_dir,s.kb_root,s.meta_path,g.CHROMA_DIR,g.KB_ROOT];"
         "assert all(p.resolve().is_relative_to(w) for p in ps),ps;assert Path(server.__file__).resolve().is_relative_to(r);"
         "assert g.CHROMA_DIR.resolve()==s.chroma_dir.resolve();"
         "assert s.domain_attribute_facts_enabled and s.spec_seat_by_ask_enabled and s.generic_var_usage_inject_enabled;"
         "print('[launch]',r.name,s.instance,'chroma',s.chroma_dir.resolve().relative_to(w),'study',(r/'data'/'study').exists(),file=sys.stderr)")
subprocess.run([sys.executable, "-c", CHECK], cwd=root, env=env, check=True)
args = [sys.executable, cmd[0]] if cmd[0].endswith(".py") else [sys.executable, "-m", cmd[0]]
if cmd[0].endswith(".py"):
    env["PYTHONPATH"] = str(root)
sys.exit(subprocess.run([*args, *cmd[1:]], cwd=root, env=env).returncode)
