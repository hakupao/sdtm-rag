// SSE 流式客户端。不读 DOM: 检索范围 / 联网 / 模型 / BYOK 由调用方算好传进来。
import { httpErrorView, refusalText } from "./notices.js";
import { t } from "./i18n.js";
export function parseSSE(raw) {
  let event = "message", data = "";
  for (const line of raw.split("\n")) {
    if (line.startsWith("event:")) event = line.slice(6).trim();
    else if (line.startsWith("data:")) data += line.slice(5).trim();
  }
  if (!data) return null;
  try { return { event, data: JSON.parse(data) }; } catch (_) { return null; }
}

// byok = js/byok.js byokRequest() 的结果或 null。null ⇒ 不发 provider 字段也不发 key 头 (服务器 key)。
export async function streamAsk({ question, history, corpus, web, model, dossier, byok },
                                { onSources, onToken, onToolCall, onToolResult, onContinue, onGrounding, onRegenerate,
                                  onDone, onError, onClose, onAbort, signal }) {
  let resp;
  // 拒绝文案要知道这次请求是不是用了访客自己的 key、选的是哪家 (js/notices.js refusalText 的 ctx)。
  const usedByok = !!(byok && byok.provider && byok.headers);
  const rctx = { byok: usedByok, providerLabel: usedByok ? byok.providerLabel : "" };
  try {
    const payload = { question, history, corpus, web, dossier };
    // spec §5 裁定: UI **永远发显式 id**, 绝不依赖默认值落到 default 组 ——
    // default 与 opus-5 今天都解析到 Opus 5, 但改 .env 的 default_model 会让二者静默分叉。
    // 下拉为空 (info 没加载出来) 时**整个字段省略**, 由服务端默认值接管, 而不是硬塞 "default"
    // ——「省略」与「显式传 default」在服务端是同一行为, 但省略不会在产物里留下一个
    // 用户根本没做过的选择。
    if (model) payload.model = model;
    const headers = { "Content-Type": "application/json" };
    // §2.1: key 只走请求头, 与 provider 字段同进同退; model 换成该 provider 的模型 id。
    if (byok && byok.provider && byok.headers) {
      payload.provider = byok.provider;
      payload.model = byok.model;
      Object.assign(headers, byok.headers);
    }
    resp = await fetch("/api/ask_stream", {
      method: "POST", headers,
      body: JSON.stringify(payload), signal,
    });
  } catch (e) {
    if (signal?.aborted) { onAbort?.(); return; }
    onError(t("err.noConnect")); return;
  }
  if (!resp.ok) {
    // §2.3: detail 对象带 code ⇒ 按表出文案, 第二参交出 detail (额度显示要用); 其余形态见 httpErrorView。
    let body = null, retryAfter = null;
    try { body = await resp.json(); } catch (_) {}
    // 读错误体时用户点了停止 ⇒ 是停止, 不是服务错误 (json() 会以 AbortError 抛, 上面吞掉了)
    if (signal?.aborted) { onAbort?.(); return; }
    try { retryAfter = resp.headers?.get?.("Retry-After") ?? null; } catch (_) {}
    const v = httpErrorView(resp.status, body, retryAfter, undefined, rctx);
    onError(v.text, v.detail, rctx); return;
  }
  const reader = resp.body.getReader();
  const dec = new TextDecoder();
  let buf = "";
  let terminal = false; // saw a done/error frame
  const dispatch = (ev) => {
    if (!ev) return;
    // 第三参 = 整个 sources 事件体。新字段 (dossier …) 不必每次改这一行的形参列表, 老
    // 调用方 (只声明两个形参) 逐字节不受影响。
    if (ev.event === "sources") onSources(ev.data.sources || [], ev.data.routed_corpus || null, ev.data);
    else if (ev.event === "token") onToken(ev.data.text || "");
    else if (ev.event === "tool_call") onToolCall?.(ev.data || {});
    else if (ev.event === "tool_result") onToolResult?.(ev.data || {});
    // 输出触顶自动续写: 纯信息事件, 正文照旧由后续的 token 事件流进同一个气泡。
    // 必须显式认下来 —— 落进 else 的话它不会出错, 但 SSE 契约闸 (后端事件 ⊆ 前端认得的)
    // 会红, 而那道闸正是防"两侧各自绿、拼起来不工作"的。
    else if (ev.event === "continue") onContinue?.(ev.data || {});
    // DM2 研读包答案闸: 每轮一个 grounding (闸结论); 不过时再来一个 regenerate, 之后的 token
    // 是第二轮答案 (前端把首轮挪进折叠区, 气泡从空开始接第二轮)。
    else if (ev.event === "grounding") onGrounding?.(ev.data || {});
    else if (ev.event === "regenerate") onRegenerate?.(ev.data || {});
    else if (ev.event === "done") { terminal = true; onDone(ev.data || {}); }
    // 流已开后的错误: error 事件带 code (§2.4; 生成失败 = stream_failed), 按界面语言出文案。
    // 没有 code 的老形态 (旧后端): 不显示服务端的英文 message, 用「生成失败」(2026-12-18 第三轮)。
    else if (ev.event === "error") {
      terminal = true;
      const d = ev.data || {};
      if (typeof d.code === "string" && d.code) onError(refusalText(d, undefined, null, rctx), d, rctx);
      else onError(t("err.genFailed"));
    }
  };
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf("\n\n")) !== -1) {
        dispatch(parseSSE(buf.slice(0, i)));
        buf = buf.slice(i + 2);
      }
    }
  } catch (e) {
    // User hit Stop -> AbortError on the pending read. Treat as a clean stop (keep partial).
    if (signal?.aborted) { onAbort?.(); return; }
    onError(t("err.interrupted")); return; // genuine network drop mid-stream
  }
  // A terminal frame cut exactly at EOF (no trailing \n\n) would otherwise be lost.
  if (!terminal && buf.trim()) dispatch(parseSSE(buf));
  // Clean TCP close with NO done/error frame (worker killed mid-stream, reverse-proxy
  // idle-timeout in 阶段3, generator died before the done yield): neither onDone nor onError
  // fired — without this the streamed answer is on screen but never persisted (lost on reload).
  if (!terminal && onClose) onClose();
}
