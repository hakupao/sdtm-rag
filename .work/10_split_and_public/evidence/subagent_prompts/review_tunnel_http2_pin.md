# 独立审查任务书: 连接器固定用 http2 (2026-11-29; 窄范围, 只读)

你是独立审查者 (规则 D: 与写这次改动的会话不是同一个 agent 类型、不是同一个上下文)。**只读**: 不改任何文件, 不提交, 不连虚拟机, 不调用 Cloudflare 的任何接口。用中文回答。

## 背景
仓库 `/Volumes/DevSSD/Project/sdtm-rag` (main, 工作区里有未提交的改动)。公开站的入口是 Cloudflare 隧道连接器 (cloudflared 容器), 定义在
`deploy/container/compose.tunnel.yml`。2026-11-29 第一次启动时发现: 连接器的 QUIC (UDP 7844) 连接建不起来, 默认设置 (auto) 下每次启动约 2 分 20 秒后才回退到 http2 连上。
协调方的决定: 让连接器固定用 http2。QUIC 为什么不通不在这次范围里。

## 要审的 diff (只有这些)
`git diff HEAD -- deploy/container/compose.tunnel.yml tests/test_deploy_public_tunnel.py` 加一个新文件
`.work/10_split_and_public/evidence/checkpoints/p3_step6_http2_mutations.py` (变异脚本, 它复用同目录的 `p3_step3.4_mutations.py`)。
工作区里其它已提交的文档不在范围内。

## 要回答的三个问题 (每个给出结论和依据)
1. **有没有放宽别的安全设置?** 对照 `git show HEAD:deploy/container/compose.tunnel.yml`: 除了多出一行环境变量和文件头注释, 镜像 (版本 + 摘要)、`user`、`cap_drop`、`security_opt`、
   `read_only`、网络与静态地址、挂载、`command`、端口、内存上限、重启策略有没有任何变化。
2. **token 的读取方式是否不变?** 仍然只经只读挂载的文件 (`TUNNEL_TOKEN_FILE`), 没有 `TUNNEL_TOKEN` 环境变量、`--token` 参数、`env_file`; 新增的环境变量会不会让任何秘密出现在
   `docker inspect` / `compose config` 里。
3. **写法是否与官方文档一致?** 官方文档「Tunnel run parameters」的 protocol 一项:
   https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/cloudflared-parameters/run-parameters/
   (canonical: `…/configure-tunnels/run-parameters/#protocol`)。写的人查到的是: 语法 `cloudflared tunnel --protocol <VALUE> run`, 默认 `auto`, 环境变量 `TUNNEL_TRANSPORT_PROTOCOL`,
   取值 `auto` / `http2` / `quic`。**请自己去核对, 不要采信这段转述**: 环境变量名、取值的拼写与大小写、用环境变量而不是命令行参数是否可行。能联网就读原页面; 读不到就明说「没能核对」, 不要凭记忆下结论。
   另外看一眼: 文件头注释里的说法有没有超出文档和实测能支持的范围。

## 顺带 (发现了就报, 不要求穷尽)
- 新增的测试 `test_tunnel_transport_protocol_pinned_to_http2` 和被改的那条断言: 有没有哪种错误的 compose 写法能让它们全绿 (规则 5 / 6: 断言维度、输入分辨力)。
  可以自己做变异, 但只能在仓库的**副本**里做 (例如把这两个文件拷到临时目录), 不要动工作区的文件。
- 变异脚本的判定有没有会把「没打上」或「红错了原因」记成 killed 的地方。
- 运行测试用 `.venv/bin/python -m pytest tests/test_deploy_public_tunnel.py -q -o addopts="" -p no:cacheprovider` (只读; 这个文件不需要 `.env`)。**不要读仓库根的 `.env`, 不要打印任何环境变量的取值。**

## 输出
结论 (PASS / PASS-with-fixes / FAIL) + 分级的问题清单 (HIGH / MEDIUM / LOW, 每条给出文件和依据) + 你没能核对的事项。不要复述背景。
