"""第二轮截图 (亮/暗 × 中日英 × 桌面/手机): 真 uvicorn + 真 webchat/, /api/* 用 page.route 截走 (回答是固定的假帧, 不是线上真答)。"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.fixtures import webchat_ui_probe as P

OUT = Path(sys.argv[1])
SRC = [
 ("domains/AE/spec.md","AE","spec","AESEV","### AESEV - **Order:** 27 - **Label:** Severity/Intensity - **Type:** Char - **Controlled Terms:** (AESEV) C66769 - **Role:** Record Qualifier - **Core:** Perm"),
 ("domains/AE/spec.md","AE","spec","AESER","### AESER - **Order:** 29 - **Label:** Serious Event - **Type:** Char - **Controlled Terms:** (NY) C66742 - **Role:** Record Qualifier - **Core:** Exp"),
 ("domains/AE/examples.md","AE","examples","Example 1","## Example 1 This example illustrates data from an AE CRF that collected AE terms as free text. AEs were coded using MedDRA..."),
 ("terminology/core/general_part4.md",None,"terminology","No Yes Response (C66742)","Used by variable(s): AE.AESER ... | Code | CDISC Submission Value | CDISC Synonym(s) | CDISC Definition |"),
 ("terminology/core/ae.md","AE","terminology","Severity/Intensity Scale for Adverse Events","Used by variable(s): AE.AESEV. ## Severity/Intensity Scale for Adverse Events (C66769) Extensible: No"),
 ("domains/AE/assumptions.md","AE","assumptions","item_1","1. The Adverse Events dataset includes clinical data describing \"any untoward medical occurrence in a patient\"..."),
 ("VARIABLE_INDEX.md",None,"index","AE — Adverse Events (Events)","### AE — Adverse Events (Events) | Variable | Label | Type | Role | Core | CT |"),
 ("domains/AE/spec.md","AE","spec","AESCAT","### AESCAT - **Order:** 20 - **Label:** Subcategory for Adverse Event"),
 ("domains/AE/spec.md","AE","spec","Controlled Terminology","### Controlled Terminology - [Device Events Action Taken with Device (C111110)]"),
 ("chapters/ch04_general_assumptions.md",None,"chapter","4.5.3 Severity","Severity and seriousness are distinct concepts ..."),
]
sources=[{"chunk_id":f"c{i}","source":s,"domain":d,"file_type":f,"section":sec,"similarity":0.6-i*0.01,"text_preview":tp,"corpus":None} for i,(s,d,f,sec,tp) in enumerate(SRC)]
ANS = {"ja":"### 一方は「どれほど重いか」、もう一方は「SAE かどうか」\n\nAESEV は事象の**重症度** (MILD / MODERATE / SEVERE) を記録し、コードリスト C66769 に紐づきます。AESER は規制上の**重篤な有害事象**に該当するかを Y / N で記録し、C66742 に紐づきます。\n\n| 変数 | 意味 | 統制用語 |\n|---|---|---|\n| AESEV | 重症度 | C66769 |\n| AESER | 重篤かどうか | C66742 (NY) |\n\n一方から他方は導けません: SEVERE な頭痛でも AESER = N になりえます。","zh":"### 一个问「多严重」, 一个问「是不是 SAE」\n\nAESEV 记录事件的**严重程度** (MILD / MODERATE / SEVERE), 绑定码表 C66769; AESER 记录事件是否满足法规定义的**严重不良事件**, 取值 Y / N, 绑定 C66742。\n\n| 变量 | 含义 | 受控术语 |\n|---|---|---|\n| AESEV | 严重程度 | C66769 |\n| AESER | 是否严重不良事件 | C66742 (NY) |\n\n两者互不推导: 一个 SEVERE 的头痛可以 AESER = N。",
       "en":"### One asks *how intense*, the other asks *is it an SAE*\n\nAESEV records the **severity** of the event (MILD / MODERATE / SEVERE), bound to codelist C66769; AESER records whether the event meets the regulatory definition of a **serious adverse event**, Y / N, bound to C66742.\n\n| Variable | Meaning | CT |\n|---|---|---|\n| AESEV | Severity | C66769 |\n| AESER | Serious event | C66742 (NY) |\n\nNeither implies the other: a SEVERE headache can have AESER = N."}
CODE = "\n\n```sql\nSELECT USUBJID, AESEV, AESER FROM AE WHERE AESER = 'Y'; -- SAE only\n```"
def frames(lang, model="haiku-5-5", verified=False):
    return [("sources",{"sources":sources,"routed_corpus":None}),("token",{"text":ANS[lang]+CODE}),
            ("done",{"model_id":model,"verified":verified,"web_status":"off","web_searches_ok":0,"models_used":[model],"fell_back":False,"continue_rounds":0,"truncated":False})]
Q={"zh":"AE 域中 AESER 与 AESEV 的区别是什么?","en":"What is the difference between AESER and AESEV in the AE domain?","ja":"AE ドメインの AESER と AESEV の違いは?"}
SIZES={"desktop":(1440,900),"mobile":(390,844)}
LOCS={"zh":"zh-CN","en":"en-US","ja":"ja-JP"}
with P.Live() as srv, sync_playwright() as pw:
    b=P.launch(pw)
    errs=[]
    for scheme in ("light","dark"):
      for lang,loc in LOCS.items():
        for size,(w,h) in SIZES.items():
            tag=f"pub_{scheme}_{lang}_{size}"
            ctx=b.new_context(locale=loc,color_scheme=scheme,viewport={"width":w,"height":h},device_scale_factor=2 if size=="mobile" else 1)
            pg=ctx.new_page(); pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("response", lambda r: errs.append(f"{r.status} {r.url}") if r.status>=400 else None)
            P.stub(pg,P.PUBLIC_INFO,ask=frames(lang)); P.ready(pg,srv.url)
            pg.screenshot(path=OUT/f"{tag}_01_empty.png")
            if size=="mobile":
                pg.click("#expand-side"); pg.wait_for_timeout(300); pg.screenshot(path=OUT/f"{tag}_02_drawer.png")
                pg.click("#side-backdrop", position={"x":370,"y":400}); pg.wait_for_timeout(300)
            else:
                pg.click("#lang-btn"); pg.wait_for_timeout(100); pg.screenshot(path=OUT/f"{tag}_02_lang_menu.png"); pg.keyboard.press("Escape")
            P.ask(pg,Q[lang]); pg.wait_for_selector(".turn-tools .flag-btn"); pg.wait_for_timeout(200)
            pg.evaluate("document.querySelector('.turn.assistant').scrollIntoView({block:'start'})"); pg.wait_for_timeout(100)
            pg.screenshot(path=OUT/f"{tag}_03_answer.png")
            pg.evaluate("document.querySelector('.sources').scrollIntoView({block:'start'})"); pg.wait_for_timeout(100)
            pg.screenshot(path=OUT/f"{tag}_04_sources.png")
            sw=pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
            if sw[0]>sw[1]: errs.append(f"横向溢出 {tag} {sw}")
            pg.click("#about-btn"); pg.wait_for_selector("#about:not([hidden])"); pg.wait_for_timeout(100)
            pg.screenshot(path=OUT/f"{tag}_05_about.png")
            pg.keyboard.press("Escape")
            pg.click("#settings-btn"); pg.wait_for_selector("#settings-panel:not([hidden])"); pg.wait_for_timeout(100)
            pg.screenshot(path=OUT/f"{tag}_06_settings.png")
            ctx.close()
      for size,(w,h) in SIZES.items():
        ctx=b.new_context(locale="zh-CN",color_scheme=scheme,viewport={"width":w,"height":h},device_scale_factor=2 if size=="mobile" else 1)
        pg=ctx.new_page()
        P.stub(pg,P.PRIVATE_INFO,ask=frames("zh","sonnet-5-5",False)); P.ready(pg,srv.url)
        pg.screenshot(path=OUT/f"priv_{scheme}_zh_{size}_01_empty.png")
        pg.select_option("#model-select","sonnet-5-5")
        P.ask(pg,Q["zh"]); pg.wait_for_selector(".turn-tools .flag-btn"); pg.wait_for_timeout(200)
        pg.screenshot(path=OUT/f"priv_{scheme}_zh_{size}_03_answer.png")
        ctx.close()
    b.close()
print("errors:", json.dumps(errs, ensure_ascii=False, indent=0))
