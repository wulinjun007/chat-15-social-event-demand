# -*- coding: utf-8 -*-
"""python3 _gen_site.py → index.html / report.md / media/*.svg / data/demand.* / samples/*.json / README.md / iterations/ROUND_LOG.md"""
import json, pathlib, sys, os, re
ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parent / "_w1516"))
from gen_common import *
from _content import *
from _repos import REPOS, PORT, EXCLUDED
try:
    from _rounds import ROUNDS
except Exception:
    ROUNDS = []
BT3 = chr(96) * 3
def J(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
rows = ranked(REPOS)
(ROOT / "samples").mkdir(exist_ok=True)
(ROOT / "samples/raw-info.json").write_text(json.dumps(raw_info(REPOS), ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "samples/ranked-repos.json").write_text(json.dumps({"queried": sh(META_ALL["queriedFrom"]) + " – " + sh(META_ALL["queriedTo"])[11:] + "（上海时间）", "weights": {"适配": 40, "协同": 30, "追踪恢复": 20, "维护许可": 10}, "repos": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
dem = [dict(cat=a, dim=b, text=c, region=d, ver=e, url=f, src=(CHAT if e != "原文核对" else "原文核对 " + DEMAND_CHECKED)) for a, b, c, d, e, f in DEMAND]
NV = sum(1 for d in dem if d["ver"] == "原文核对")
import _content as _C
NU = sum(1 for d in dem if d["ver"] == "对话未核验"); NN = sum(1 for d in dem if d["ver"] == "名称不符")
for _s in [*_C.ACTION, *[r[2] for r in _C.RISKS], *_C.ASK]:
    for _m in re.findall(r"(\d+) 条未核验", _s):
        assert int(_m) == sum(1 for d in dem if d["ver"] == "对话未核验"), ("未核验条数写错", _m)
(ROOT / "data/demand.json").write_text(json.dumps({"checked": DEMAND_CHECKED, "note": "对话未核验 = " + CHAT, "rows": dem}, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "data/demand.js").write_text("window.DEMAND=" + json.dumps(dem, ensure_ascii=False) + ";\n", encoding="utf-8")
PAGE, INK, MUT, RULE, SUN, SAT, RING, MUS, OK = "#fbfaf3", "#1d1f1a", "#4f5249", "#cfd2c2", "#9a5530", "#245f8c", "#1d1f1a", "#7a5b12", "#3f6b35"
CON = "#9a5530"
def topo_bg(w, h):
    o = []
    for k in range(6):
        y = 40 + k * (h - 60) / 6
        o.append('<path d="M0 %.0f C%.0f %.0f %.0f %.0f %.0f %.0f S%.0f %.0f %d %.0f" fill="none" stroke="%s" stroke-opacity=".18"/>' % (y, w*.2, y-24, w*.35, y+26, w*.55, y, w*.85, y-20, w, y+6, CON))
    return "".join(o)
def frame(w, h):
    return '<rect x="6" y="6" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1"/><rect x="11" y="11" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1"/>' % (w-12, h-12, INK, w-22, h-22, INK)
SANS = "PingFang SC, Noto Sans CJK SC, Microsoft YaHei, sans-serif"; NUM = "Arial Narrow, Roboto Condensed, Helvetica Neue, Arial, sans-serif"; MONO = "Menlo, Consolas, Liberation Mono, monospace"
def repo_svg(r):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 320" role="img" aria-label="%s：%d 分，%s">' % (E(r["name"]), r["score"], E(r["status"])),
         '<rect width="560" height="320" fill="%s"/>' % PAGE, topo_bg(560, 320), frame(560, 320)]
    o.append('<rect x="24" y="34" width="104" height="80" fill="%s" stroke="%s" stroke-width="2"/><text x="76" y="96" text-anchor="middle" font-family="%s" font-size="58" font-weight="700" fill="%s">%02d</text>' % (PAGE, INK, NUM, SUN if r["rank"] <= 3 else INK, r["rank"]))
    o.append('<text x="150" y="56" font-family="%s" font-size="12" fill="%s" letter-spacing="1.5">%s</text>' % (MONO, MUT, E(r["status"])))
    o.append('<text x="150" y="82" font-family="%s" font-size="19" font-weight="700" fill="%s">%s</text>' % (MONO, INK, E(r["name"])))
    o.append('<text x="150" y="104" font-family="%s" font-size="12.5" fill="%s">★ %s · %s · %s · %s</text>' % (MONO, MUT, r["stars"], E(r["lic"]), r["sha"], r["date"][:10] + ("（已归档）" if r["archived"] else "")))
    o.append('<line x1="22" y1="128" x2="538" y2="128" stroke="%s" stroke-width="2"/>' % INK)
    segs = [("适配", r["fit"], 40), ("协同", r["col"], 30), ("追踪恢复", r["run"], 20), ("维护许可", r["mt"], 10)]
    x = 22
    for i, (k, v, mx) in enumerate(segs):
        w = 516 * mx / 100
        o.append('<rect x="%.1f" y="142" width="%.1f" height="16" fill="none" stroke="%s"/>' % (x, w - 4, INK))
        o.append('<rect x="%.1f" y="142" width="%.1f" height="16" fill="%s"/>' % (x, (w - 4) * v / mx, [SAT, OK, MUS, MUT][i]))
        o.append('<text x="%.1f" y="176" font-family="%s" font-size="12" fill="%s">%s %d/%d</text>' % (x, SANS, INK, k, v, mx))
        x += w
    o.append('<text x="538" y="214" text-anchor="end" font-family="%s" font-size="44" font-weight="700" fill="%s">%d</text>' % (NUM, INK, r["score"]))
    for i, ln in enumerate(wrap("可借：" + r["mech"], 30)[:3]): o.append('<text x="22" y="%d" font-family="%s" font-size="14.5" fill="%s">%s</text>' % (206 + i * 21, SANS, INK, E(ln)))
    for i, ln in enumerate(wrap(r["note"], 40)[:3]): o.append('<text x="22" y="%d" font-family="%s" font-size="12.5" fill="%s">%s</text>' % (272 + i * 17, SANS, MUT, E(ln)))
    o.append("</svg>")
    return "\n".join(o)
(ROOT / "media/repos").mkdir(parents=True, exist_ok=True)
for r in rows: (ROOT / ("media/repos/%02d.svg" % r["rank"])).write_text(repo_svg(r), encoding="utf-8")
def branch_svg(B):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="%s：正常、超时、人工退回三条路">' % E(B["title"]), '<rect width="900" height="420" fill="%s"/>' % PAGE, topo_bg(900, 420), frame(900, 420)]
    o.append('<text x="30" y="60" font-family="%s" font-size="22" font-weight="800" fill="%s">%s</text>' % (SANS, INK, E(B["title"])))
    o.append('<rect x="300" y="78" width="300" height="40" fill="%s"/><text x="450" y="104" text-anchor="middle" font-family="%s" font-size="15" font-weight="700" fill="%s">%s</text>' % (INK, SANS, PAGE, E(B["start"])))
    cols = [("正常", B["normal"], SAT), ("超时", B["timeout"], MUS), ("人工退回", B["reject"], SUN)]
    for i, (k, steps, col) in enumerate(cols):
        x = 30 + i * 290
        o.append('<path d="M450 118 V138 H%d V158" fill="none" stroke="%s" stroke-width="2"/>' % (x + 125, INK))
        o.append('<rect x="%d" y="158" width="250" height="36" fill="%s"/><text x="%d" y="182" text-anchor="middle" font-family="%s" font-size="16" font-weight="800" fill="#fff">%s</text>' % (x, col, x + 125, SANS, k))
        for j, s in enumerate(steps):
            y = 208 + j * 66
            o.append('<rect x="%d" y="%d" width="250" height="54" fill="none" stroke="%s" stroke-width="1.5"/>' % (x, y, col))
            for li, ln in enumerate(wrap(s, 17)[:2]): o.append('<text x="%d" y="%d" font-family="%s" font-size="13.5" fill="%s">%s</text>' % (x + 12, y + 22 + li * 19, SANS, INK, E(ln)))
            if j < len(steps) - 1: o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"/>' % (x + 125, y + 54, x + 125, y + 66, col))
    o.append("</svg>")
    return "\n".join(o)
(ROOT / "media/branches.svg").write_text(branch_svg(BRANCHES), encoding="utf-8")
for k, lab in [("hero", "AI 生成插画：长桌上的桌游卡牌、速写本和书，几双手伸向桌面"), ("walk", "AI 生成插画：十来个人沿梧桐老街一起散步的背影")]:
    if (ROOT / ("media/%s-ai.jpg" % k)).exists(): img_svg(ROOT / ("media/%s-ai.jpg" % k), ROOT / ("media/%s-ai.svg" % k), lab)
T3 = J("trials/t3_py.json"); OA1 = J("trials/t3_openactive_first.json"); OA = J("trials/t3_openactive.json"); T1 = J("trials/t1_result.json"); T5 = J("trials/t5_result.json"); T5L = J("trials/t5_live_result.json")
kmOK = all(k["maxAbsDiff"] == 0 and not k["missingT"] for k in T3["km"]) if T3 else None
rrOK = sum(1 for x in T3["rrule"] if x["same"]) if T3 else 0
oa1 = len(OA1["items"][0]["failures"]) if OA1 else None
TOP3 = [
 ("lifelines %s" % (T3["versions"]["lifelines"] if T3 else ""), "实测通过" if kmOK else "待跑",
  "用构造示例的 10 场记录，分别按连续缺席 2/3/4 场算流失，把时长和事件交给 KaplanMeierFitter。三种口径下，复参簿曲线和 lifelines 在每个事件点上完全一致（最大差 0）。",
  "cd trials\nnode t3_export.js > t3_input.json\npip install lifelines python-dateutil\npython t3_top3.py t3_input.json > t3_py.json"),
 ("dateutil %s" % (T3["versions"]["dateutil"] if T3 else ""), "实测通过" if T3 and rrOK == len(T3["rrule"]) else "待跑",
  "7 条排期规则（每周四、每周二四、隔周六、每月第三个周六、每月第一个周日、每月最后一个周五、每月第五个周六）与 dateutil.rrule 输出逐日比较，%d/%d 一致。第五个周六只出现在有五个周六的月份，两边都跳过了其它月。" % (rrOK, len(T3["rrule"]) if T3 else 7),
  "cd trials\npython t3_top3.py t3_input.json  # 同上一条命令，结果里的 rrule 部分"),
 ("OpenActive data-model-validator %s" % (OA["version"] if OA else ""), "实测通过" if OA and OA["failureTotal"] == 0 else "待跑",
  "第一次把「周四桌游夜」导出成 ScheduledSession，每条 %s 项 failure：缺 url、organizer 的 @id、地址三个字段，活动不在活动表里。查了官方活动表（768 个概念），只有身体活动，没有桌游、读书会、写生。改成城市散步用 Walking 概念、补齐字段后，3 条场次 0 failure，剩 %s 条推荐字段提醒（如 leader、remainingAttendeeCapacity）。其它类别改导出 schema.org EventSeries。" % (oa1, OA["items"][0]["warnings"] if OA else "?"),
  "cd trials\nnpm install @openactive/data-model-validator\nnode t3_openactive.js > t3_openactive.json"),
]
VR = []
if T1: VR.append(("t1 核心算法单元测试（node）", "%d/%d 通过" % (T1["passed"], T1["total"]), "trials/t1_result.json"))
if T3: VR.append(("t3 留存曲线 vs lifelines", "3/3 口径一致" if kmOK else "不一致", "trials/t3_py.json")); VR.append(("t3 排期 vs dateutil.rrule", "%d/%d 一致" % (rrOK, len(T3["rrule"])), "trials/t3_py.json"))
if OA: VR.append(("t3 OpenActive 校验器", "首次每条 %s 项 failure → 修正后 %d" % (oa1, OA["failureTotal"]), "trials/t3_openactive_first.json → t3_openactive.json"))
if T5: VR.append(("t5 页面与工具（本地，Chromium）", "%d/%d 通过" % (sum(c["ok"] for c in T5["checks"]), len(T5["checks"])), "trials/t5_result.json"))
if T5L: VR.append(("t5 页面与工具（线上地址）", "%d/%d 通过" % (sum(c["ok"] for c in T5L["checks"]), len(T5L["checks"])), "trials/t5_live_result.json"))
HC = ROOT / "trials/head_check.txt"
if HC.exists():
    ls = [l for l in HC.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    VR.append(("curl -I 线上文件", "%d/%d 返回 200" % (sum(1 for l in ls if l.startswith("200")), len(ls)), "trials/head_check.txt"))
VR.append(("需求库核验", "原文核对 %d 条 · 对话未核验 %d 条 · 名称不符 %d 条" % (NV, NU, NN), "data/demand.json（核验时间 %s）" % DEMAND_CHECKED))
def sec(num, cls, mo, title, body, sid=None):
    sid = sid or "s" + num
    return '<section class="pg %s" id="%s" aria-labelledby="h-%s"><div class="pg-head"><span class="day" aria-hidden="true">%s</span><span class="mo">%s</span><h2 id="h-%s">%s</h2></div>%s</section>' % (cls, sid, sid, num, E(mo), sid, E(title), body)
STC_CLS = {"实测通过": "st-p", "实测受限": "st-l", "官方演示可见": "st-d", "源码或文档可见": "st-s", "待核验": "st-w"}
s01 = '<div class="qa">' + "".join("<div><b>%s 问</b>%s</div>" % (E(a), E(b)) for a, b in EXPERT_Q) + "</div>"
s01 += '<h3>用 ①–⑤ 重写需求</h3><ol class="rw">' + "".join("<li><b>%s</b><span>%s</span></li>" % (E(a), E(b)) for a, b in REWRITE) + "</ol>"
s02 = '<p class="lede">下面四档是按年薪层级推的思考方式差别，<b>全部是推断</b>，不是对任何人的调查。</p>' + tbl(["年薪档（推断）", "怎么看活动", "评估闭环", "对抗检查", "目标函数"], [[E(a), E(b), E(c), E(d), E(e)] for a, b, c, d, e in TIERS], label="年薪分层思维")
rep_rows = [[str(r["rank"]), '<a href="https://github.com/%s" rel="noopener">%s</a>' % (E(r["name"]), E(r["name"])), str(r["stars"]), E(r["lic"]), '<code>%s</code> %s' % (r["sha"], r["date"][:10]) + ("（已归档）" if r["archived"] else ""), "%d+%d+%d+%d=<b>%d</b>" % (r["fit"], r["col"], r["run"], r["mt"], r["score"]), '<span class="st %s">%s</span>' % (STC_CLS.get(r["status"], ""), E(r["status"])), E(r["mech"])] for r in rows]
s03 = '<p class="lede">共 %d 个仓库，%s 通过 GitHub 连接器逐个读了默认分支最新提交和许可证（上海时间）。打分：适配 40 / 协同 30 / 追踪恢复 20 / 维护许可 10。</p>' % (len(rows), E(sh(META_ALL["queriedFrom"]) + " – " + sh(META_ALL["queriedTo"])[11:]))
s03 += tbl(["#", "仓库", "★", "许可", "最新提交", "得分", "状态", "可借的机制"], rep_rows, label="仓库评分表")
s03 += '<p class="small">未纳入：' + "；".join("%s（%s）" % (E(a), E(b)) for a, b in EXCLUDED) + "</p>"
s03 += '<h3>Top 3 试跑</h3><div class="top3">' + "".join('<div><h4>%s <span class="st %s">%s</span></h4><p>%s</p><pre tabindex="0" role="region" aria-label="%s 的复现命令">%s</pre></div>' % (E(n), STC_CLS.get(s, ""), E(s), E(t), E(n), E(c)) for n, s, t, c in TOP3) + "</div>"
s03 += '<div class="port"><h3>最值得移植：%s</h3><p>%s</p></div>' % (E(PORT[0]), E(PORT[1]))
s03 += '<h3>三条路：正常 / 超时 / 人工退回</h3><figure class="wide"><img src="media/branches.svg" alt="一场活动记录的三条路：正常、超时、人工退回" width="900" height="420" loading="lazy"></figure>'
s03 += '<h3>每个仓库一张卡</h3><div class="cards">' + "".join('<img src="media/repos/%02d.svg" alt="#%d %s，%d 分，%s" width="560" height="320" loading="lazy">' % (r["rank"], r["rank"], E(r["name"]), r["score"], E(r["status"])) for r in rows) + "</div>"
s04 = '<div class="qa">' + "".join("<div><b>%d. %s</b>%s</div>" % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(FP)) + '</div><div class="act"><h3>结论行动</h3><ol>' + "".join("<li>%s</li>" % E(x) for x in ACTION) + "</ol></div>"
tool_html = (ROOT / "_tool.html").read_text(encoding="utf-8")
s05 = '<p class="lede">主理人每场活动后贴一行记录，就能看到到场率、新人和回头、留存曲线和常客。第二页按「每月第三个周六」这类规则排日期，导出 OpenActive / schema.org JSON 和 .ics。全部在浏览器里算，不上传。</p>' + tool_html
s05 += '<figure class="wide"><img src="media/walk-ai.svg" alt="AI 生成插画：十来个人沿梧桐老街一起散步的背影" width="1024" height="768" loading="lazy"><figcaption class="cap">AI 生成 · 示意插画，不是真实活动照片</figcaption></figure>'
lib = '<p class="lede">%d 条：原文核对 %d 条（%s 打开原页核对），对话未核验 %d 条，名称不符 %d 条。未核验条目一律标注「%s」。</p>' % (len(dem), NV, E(DEMAND_CHECKED), NU, NN, E(CHAT))
lib += '<div class="lib-f"><label for="f-cat">类别</label><select id="f-cat"><option value="">全部</option></select><label for="f-ver">核验</label><select id="f-ver"><option value="">全部</option><option>原文核对</option><option>对话未核验</option><option>名称不符</option></select><label for="f-q">搜索</label><input id="f-q" placeholder="如：周频、免费"><span id="lib-n" class="small"></span></div>'
lib += '<div class="tw" tabindex="0" role="region" aria-label="需求库"><table class="lib"><thead><tr><th>类别</th><th>维度</th><th>内容</th><th>地区</th><th>核验</th></tr></thead><tbody id="lib-body"></tbody></table></div>'
lib += '<h3>从库里能读出的规律（推断）</h3><ul><li>回头靠固定时间地点：Frisco 小组和 Sketchbook London 都写明了固定节奏（周频、每周换地点）。</li><li>报名数不可靠：Frisco 组织者明确说到场是事后登记的，而且有不报名就来的人。所以复参簿以到场为准。</li><li>开场先「大桌」再分小桌，是在处理迟到和新人：这个结构可以直接借给其它活动。</li></ul>'
s06 = tbl(["方向", "会发生什么"], [[E(a), E(b)] for a, b in SCALE100], label="100 倍分析")
s07 = tbl(["#", "风险", "说明", "处理"], [[str(i + 1), "<b>%s</b>" % E(a), E(b), E(c)] for i, (a, b, c) in enumerate(RISKS)], label="20 个风险")
s08 = tbl(["#", "模型", "怎么用"], [[str(i + 1), "<b>%s</b>" % E(a), E(b)] for i, (a, b) in enumerate(MODELS)], label="20 个思维模型") + "<h3>额外模型</h3>" + tbl(["模型", "怎么用"], [["<b>%s</b>" % E(a), E(b)] for a, b in MODELS_EXTRA], label="额外模型")
s09 = tbl(["轮次", "时间（上海）", "问题", "怎么发现", "怎么改", "怎么验证"], [[E(x) for x in r] for r in ROUNDS], label="五轮记录") if ROUNDS else "<p>进行中。</p>"
s10 = tbl(["检查", "结果", "记录"], [[E(a), "<b>%s</b>" % E(b), "<code>%s</code>" % E(c)] for a, b, c in VR], label="验证") + '<h3>需要你本人确认</h3><ul>' + "".join("<li>%s</li>" % E(x) for x in ASK) + "</ul>"
nav = [("s01", "需求"), ("s02", "分层"), ("s03", "仓库"), ("s04", "原理"), ("lib", "需求库"), ("tool", "复参簿"), ("s06", "100×"), ("s07", "风险"), ("s08", "模型"), ("s09", "五轮"), ("verify", "验证")]
h = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="description" content="%s"><link rel="stylesheet" href="styles.css"></head><body><a class="skip" href="#tool">跳到复参簿</a><div class="wrap">' % (E(TITLE), E(SUB))]
h.append('<header class="cover"><div class="cv-l"><div class="cv-date"><b>15</b><span>图幅 · 对话编号<br>CHAT 15 · 线下兴趣活动<br>比例尺：五类 × 五维</span></div><h1>%s</h1><p class="sub">%s</p><div class="kpis"><div><b>%d</b><span>需求库条目</span></div><div><b>%d</b><span>原文核对</span></div><div><b>%d</b><span>候选仓库</span></div><div><b>3</b><span>Top3 实测</span></div></div><nav class="toc" aria-label="目录">%s</nav></div><figure class="cv-r"><img src="media/hero-ai.svg" alt="AI 生成插画：长桌上的桌游卡牌、速写本和书，几双手伸向桌面" width="1024" height="576"><figcaption class="cap">AI 生成 · 示意插画</figcaption></figure></header>' % (E(TITLE), E(SUB), len(dem), NV, len(rows), "".join('<a href="#%s">%s</a>' % (a, E(b)) for a, b in nav)))
h.append('<main>')
h.append(sec("01", "", "专家 4 问 · 需求重写", "先问清楚，再重写需求", s01))
h.append(sec("02", "", "年薪分层 · 全部为推断", "不同层级怎么看这件事", s02))
h.append(sec("03", "", "GitHub 仓库 · 逐个核验", "%d 个真实仓库，Top3 已试跑" % len(rows), s03))
h.append(sec("04", "", "第一性原理 7 问", "人为什么会第二次来", s04))
h.append(sec("05", "sat", "建站 · 需求库（带核验状态）", "五类活动的人数、价格、频率、结构、回头信号", lib, "lib"))
h.append(sec("05", "sun", "建站 · 交互工具「复参簿」", "记到场，看谁会再来", s05, "tool"))
h.append(sec("06", "", "100 倍分析 · 只分析不改代码", "放大 100 倍会坏在哪", s06))
h.append(sec("07", "", "对照 HMI 主线", "20 个风险", s07))
h.append(sec("08", "", "思维模型", "20 个模型 + 额外 3 个", s08))
h.append(sec("09", "", "5 轮去 AI 味 · iterations/ROUND_LOG.md", "每轮修一个真问题", s09))
h.append(sec("10", "sat", "验证 · 只放在这一页", "验证结果", s10, "verify"))
h.append('</main><footer><p>代码 MIT。需求库中标「对话未核验」的条目：%s。插画为 AI 生成。仓库数据查询于 %s（上海时间）。报告全文：<a href="report.md">report.md</a> · 源码：<a href="https://github.com/wulinjun007/%s">GitHub</a></p></footer></div>' % (E(CHAT), E(sh(META_ALL["queriedTo"])), SLUG))
h.append('<script src="lib/core.js"></' + 'script><script src="data/demand.js"></' + 'script><script src="app.js"></' + 'script></body></html>')
(ROOT / "index.html").write_text("".join(h), encoding="utf-8")
md = "# %s\n\n%s\n\n- 线上：%s\n- 视觉风格：%s\n- 仓库数据查询于 %s（上海时间）\n\n" % (TITLE, SUB, URL, STYLE, sh(META_ALL["queriedTo"]))
md += "## 01 专家 4 问 + 需求重写\n\n" + "".join("- **%s**：%s\n" % (a, b) for a, b in EXPERT_Q) + "\n" + "".join("- **%s** %s\n" % (a, b) for a, b in REWRITE)
md += "\n## 02 年薪分层思维（全部为推断）\n\n" + mt(["年薪档", "怎么看活动", "评估闭环", "对抗检查", "目标函数"], TIERS)
md += "\n## 03 GitHub 仓库（%d 个）\n\n" % len(rows) + mt(["#", "仓库", "★", "许可", "最新提交", "适配", "协同", "追踪恢复", "维护许可", "总分", "状态", "可借的机制", "说明"], [[r["rank"], r["name"], r["stars"], r["lic"], "%s %s" % (r["sha"], r["date"]) + ("（已归档）" if r["archived"] else ""), r["fit"], r["col"], r["run"], r["mt"], r["score"], r["status"], r["mech"], r["note"]] for r in rows])
md += "\n未纳入：" + "；".join("%s（%s）" % x for x in EXCLUDED) + "\n\n### Top3 试跑\n\n" + "".join("**%s · %s**\n\n%s\n\n%s\n%s\n%s\n\n" % (n, s, t, BT3, c, BT3) for n, s, t, c in TOP3)
md += "### 最值得移植：%s\n\n%s\n\n### 三分支图\n\nmedia/branches.svg：正常（%s）/ 超时（%s）/ 人工退回（%s）。每仓一张 SVG：media/repos/01–%02d.svg。\n" % (PORT[0], PORT[1], " → ".join(BRANCHES["normal"]), " → ".join(BRANCHES["timeout"]), " → ".join(BRANCHES["reject"]), len(rows))
md += "\n## 04 第一性原理 7 问\n\n" + "".join("%d. **%s** %s\n" % (i + 1, a, b) for i, (a, b) in enumerate(FP)) + "\n**结论行动**\n\n" + "".join("- %s\n" % x for x in ACTION)
md += "\n## 05 建站\n\n- 交互工具「复参簿」：贴每场「日期, 报名数, 到场代号」→ 到场率、新人/回头、3 场内再来、常客、Kaplan–Meier 留存曲线（连续缺席 N 场算流失，N=3 为建议值，最近来过的人按删失处理），导出 CSV；第二页按 RRULE 式规则排期，导出 OpenActive（城市散步）/ schema.org EventSeries（其它类）JSON 和 .ics。数据只存本机浏览器，识别手机号和邮箱并打码。\n- 需求库：%d 条，原文核对 %d / 对话未核验 %d / 名称不符 %d；对话未核验条目标注「%s」。\n- 插画：media/hero-ai.svg、media/walk-ai.svg，GenerateImage 生成，页面标注「AI 生成」。\n- 视觉：%s（浅草绿底上铺淡棕等高线、米白图幅纸配双线图廓和角标、赭石色图幅编号、水系蓝链接与路线红强调，不用渐变色块）。\n- 发布：main 与 gh-pages 同步，Pages 只从 gh-pages 根目录提供，含 .nojekyll，不用 Actions。\n" % (len(dem), NV, NU, NN, CHAT, STYLE)
md += "\n### 需求库\n\n" + mt(["类别", "维度", "内容", "地区", "核验", "出处"], [[d["cat"], d["dim"], d["text"], d["region"], d["ver"], d["url"] or "—"] for d in dem])
md += "\n## 06 100 倍分析（只分析，不改代码）\n\n" + mt(["方向", "会发生什么"], SCALE100)
md += "\n## 07 对照 HMI 主线的 20 个风险\n\n" + mt(["#", "风险", "说明", "处理"], [[i + 1, a, b, c] for i, (a, b, c) in enumerate(RISKS)])
md += "\n## 08 思维模型\n\n" + mt(["#", "模型", "怎么用"], [[i + 1, a, b] for i, (a, b) in enumerate(MODELS)]) + "\n额外模型：\n\n" + mt(["模型", "怎么用"], MODELS_EXTRA)
md += "\n## 09 5 轮去 AI 味\n\n" + (mt(["轮次", "时间", "问题", "怎么发现", "怎么改", "怎么验证"], ROUNDS) if ROUNDS else "进行中。\n")
md += "\n## 10 验证 {#verify}\n\n" + mt(["检查", "结果", "记录"], VR) + "\n## 需要你本人确认\n\n" + "".join("- %s\n" % x for x in ASK)
(ROOT / "report.md").write_text(md, encoding="utf-8")
if ROUNDS:
    (ROOT / "iterations/ROUND_LOG.md").write_text("# ROUND_LOG — 对话 15 五轮去 AI 味（上海时间）\n\n" + "".join("## %s｜%s\n\n- 问题：%s\n- 怎么发现：%s\n- 怎么改：%s\n- 怎么验证：%s\n\n" % tuple(r) for r in ROUNDS), encoding="utf-8")
(ROOT / "README.md").write_text("# %s\n\n%s\n\n%s\n\n- 在线：%s\n- 报告：report.md\n- 工具：index.html#tool（lib/core.js 为纯函数，可在 node 里 require）\n- 需求库：data/demand.json\n\nPages 只从 gh-pages 分支根目录发布。代码 MIT。需求库中标「对话未核验」的条目：%s。\n" % (SLUG, TITLE, SUB, URL, CHAT), encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
print("ok", len(rows), "repos;", len(dem), "demand;", NV, NU, NN, "; VR", len(VR))
