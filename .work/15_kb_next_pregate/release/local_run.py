"""在本工作区根目录跑 `python -m <模块> <参数…>`: 只从主仓 .env 取 OPENAI_API_KEY 交给子进程 (不打印、不落盘、不上命令行); 先清掉全部 SDTM_RAG_*, 用代码默认值。
用法: .venv/bin/python local_run.py <主仓 .env> <模块> <参数…>"""
import os, subprocess, sys
from dotenv import dotenv_values
env = {k: v for k, v in os.environ.items() if not k.upper().startswith("SDTM_RAG_") and not k.endswith("_API_KEY")}
env.update(LITELLM_MODE="PRODUCTION", PYTHONDONTWRITEBYTECODE="1", OPENAI_API_KEY=dotenv_values(sys.argv[1])["OPENAI_API_KEY"])
cmd = sys.argv[2:] if sys.argv[2].endswith(".py") else ["-m", *sys.argv[2:]]
sys.exit(subprocess.run([sys.executable, *cmd], env=env).returncode)
