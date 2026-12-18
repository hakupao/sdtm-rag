# 文案长尾生成脚本 (2026-12-18, 存档)

当时在 `/tmp/pipefish_runs/` 下运行; 脚本里的路径按那个目录写死。复跑:

```bash
mkdir -p /tmp/pipefish_runs && cp .work/12_content_polish/evidence/copy_longtail/scripts/*.py /tmp/pipefish_runs/
# 改前文案表 (tables.json 的 "old"): 取 e62353e 的 webchat/js/i18n.js
git show e62353e:webchat/js/i18n.js > /tmp/pipefish_runs/i18n_old.mjs
node -e 'import("/tmp/pipefish_runs/i18n_old.mjs").then(m=>{const o={};for(const k of m.keys())o[k]=m.entry(k);console.log(JSON.stringify({old:o}))})' > /tmp/pipefish_runs/tables.json
python3 /tmp/pipefish_runs/finalize.py     # zh_reworded_2026_12_18.json + p3_4c 末节 + 两个承诺指纹
python3 /tmp/pipefish_runs/changes_md.py   # CHANGES.md
```

- `changes.py` + `apply.py`: 新句表与写入 i18n.js (一次性, 已应用; 之后的修订直接改 i18n.js)。
- `dump_red.py`: 改前私有档英 / 日界面残留扫描 (`s1_red.txt`)。
- 脚本须在仓库根下运行 (以 `git rev-parse --show-toplevel` 定位仓根)。
