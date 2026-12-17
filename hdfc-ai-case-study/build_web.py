"""Build web/index.html from pdf/case-study.html.

One long scrolling page: cards with hidden details, charts, and a
download menu for the two PDFs. Run after editing the PDF source:
    python3 build_web.py
"""
import re
import json
import html as H
from pathlib import Path

ROOT = Path(__file__).parent
SRC = (ROOT / "pdf" / "case-study.html").read_text()
BODY = SRC[SRC.index("<body>") + 6 : SRC.index("</body>")]


# ---------- parsing helpers ----------
def section(num):
    i = BODY.index(f"<h2>{num}. ")
    j = BODY.find("<h2", i + 5)
    return BODY[i:j]


def appendix_html():
    return BODY[BODY.index('<h2 class="pb">Appendix A') :]


def rows(tbl):
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", tbl, re.S):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)
        out.append(cells)
    return out


def tables(s):
    return re.findall(r"<table>(.*?)</table>", s, re.S)


def items(s):
    return re.findall(r"<li>(.*?)</li>", s, re.S)


def text(s):
    return H.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def after(s, marker):
    return s[s.index(marker) :]


def num(s):
    return float(re.sub(r"[^\d.\-]", "", s.replace("−", "-")) or 0)


# ---------- data ----------
s1 = section(1)
summary = items(s1)
goals_pills = re.findall(r'<span class="pill">(.*?)</span>', s1)
summary_cards = []
for li in summary[1:]:
    m = re.match(r"<b>(.*?)</b>\s*(.*)", li, re.S)
    body = m.group(2).strip()
    summary_cards.append((m.group(1).rstrip(":."), body[0].upper() + body[1:]))

s2 = section(2)
goal_rows = rows(tables(s2)[0])[1:]
goal_kpi = ["1.78%", "32%", "53%", "2.10 lakh", "0.44%", "6.28 lakh"]
GOAL_MORE = ["What ROA means", "Deposit mix", "Loan mix", "Staff numbers", "Credit cost and NPA", "Complaint breakdown"]
goal_kpi_label = [
    "return on assets",
    "of deposits in savings and current accounts",
    "of loans are retail",
    "staff",
    "credit cost a year",
    "complaints a year (+37%)",
]

s3 = section(3)
weights = re.findall(r'<span class="pill">(.*?)</span>', s3)
s3_intro = re.findall(r"<p>(.*?)</p>", s3, re.S)
prio = rows(tables(s3)[0])[1:]
left_out = re.findall(r"<p><b>(.*?)\s*\(score ([\d.]+)\):</b>\s*(.*?)</p>", s3, re.S)
appB = after(BODY, "<h2>Appendix B")
score_rows = [r for r in rows(tables(appB)[0])[1:]]
scores = [(text(r[0]).replace("Customer service / ", "").replace("Operations (shared)", "Operations as a whole"), num(text(r[6])), text(r[7])) for r in score_rows]
score_q = [[int(num(text(c))) for c in r[1:6]] for r in score_rows]
# the five scoring questions: short title, weight, full question
Q_TITLES = ["Value at stake", "AI share", "Data", "Customer risk", "Language fit"]
Q_RAW = re.findall(r'<span class="pill">(.*?)</span>', s3)
Q_WEIGHTS = [int(re.search(r"\((?:(\d+)% of the score|(\d+)%)\)", q).group(1) or re.search(r"\((?:(\d+)% of the score|(\d+)%)\)", q).group(2)) for q in Q_RAW]
Q_TEXT = [re.sub(r"\s*\((?:\d+% of the score|\d+%)\)\s*$", "", q) for q in Q_RAW]

s4 = section(4)
s4_paras = re.findall(r"<p>(.*?)</p>", s4, re.S)
groups = []
for title, block in re.findall(r"<h3>(.*?)</h3>(.*?)(?=<h3>|$)", s4, re.S):
    cards = []
    for uc in re.findall(r'<div class="uc">(.*?)</div></div>(?=\s*<div class="uc">|\s*<h3>|\s*$)', block, re.S):
        hm = re.search(r'<div class="h"><b>(.*?)</b> · (.*?) · <span class="grey">Goal: (.*?)</span></div>', uc, re.S)
        g = re.search(r'<div class="g">(.*?)</div><div class="f">', uc + '<div class="f">', re.S).group(1)
        boxes = re.findall(r"<div>(.*?)</div>", g, re.S)
        f = re.search(r'<div class="f">(.*)', uc, re.S).group(1)
        ev, sv = re.split(r"\s*·\s*<i>How Sarvam fits:</i>\s*", f, maxsplit=1)
        ev = re.sub(r"^<i>Evidence:</i>\s*", "", ev)
        changes = re.sub(r"^<i>What AI changes:</i>\s*", "", boxes[0])
        impact = re.sub(r"^<i>Impact:</i>\s*", "", boxes[1])
        cost = boxes[2] if len(boxes) > 2 else ""
        grade = re.match(r"(Strong|Medium|Weak)", text(ev)).group(1)
        ev_rest = re.sub(r"^(Strong|Medium|Weak):\s*", "", ev)
        im = re.search(r"About (₹[\d,]+ Cr) a year", text(impact))
        cards.append(
            dict(
                vertical=hm.group(1), metric=hm.group(2), goal=hm.group(3),
                changes=changes, impact=impact, cost=cost, grade=grade,
                evidence=ev_rest, sarvam=sv,
                headline=im.group(1) if im else None,
            )
        )
    groups.append((title, cards))

s6 = section(5)
order_p = re.search(r"<p><b>How use cases are ordered.</b>(.*?)</p>", s6, re.S).group(1)
qs = re.findall(r"\(\d\) (.*?\?)", order_p)
order_rule = order_p[order_p.rindex("?") + 1 :].strip()
blocks = rows(tables(s6)[0])[1:]
deps = items(re.search(r"<ul>(.*?)</ul>", s6, re.S).group(1))
phase_tbl = tables(s6)[1]
phases = []
for r in re.findall(r"<tr[^>]*>(.*?)</tr>", phase_tbl, re.S)[1:]:
    cells = re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)
    if 'class="band"' in r or (len(cells) == 1 and cells[0].startswith("Phase")):
        pass
    if len(cells) == 1 and text(cells[0]).startswith("Phase"):
        t = text(cells[0])
        name, _, sub = t.partition(":")
        phases.append(dict(name=name.strip(), sub=sub.strip(), items=[], check=""))
    elif len(cells) == 1:
        phases[-1]["check"] = cells[0]
    else:
        nm = re.search(r"<b>(.*?)</b><br><span class=\"grey\">(.*?)</span>", cells[0])
        phases[-1]["items"].append(dict(name=nm.group(1), vert=nm.group(2), what=cells[1], why=cells[2]))

s7 = section(6)
s7_intro = re.search(r"<p>(.*?)</p>", s7, re.S).group(1)
layers = rows(tables(s7)[0])[1:]

s8 = section(7)
banks = rows(tables(s8)[0])[1:]
lowlights = items(re.search(r"<h3>Some lowlights</h3>\s*<ul[^>]*>(.*?)</ul>", s8, re.S).group(1))
heading = rows(tables(s8)[1])[1:]

s9 = section(8)
s9_intro = re.search(r"<p>(.*?)</p>", s9, re.S).group(1)
risks = rows(tables(s9)[0])[1:]

title = text(re.search(r"<h1>(.*?)</h1>", BODY, re.S).group(1))


# ---------- view helpers ----------
def details(label, inner, cls=""):
    return f'<details class="more {cls}"><summary><span>{label}</span><i class="chev"></i></summary><div class="more-body">{inner}</div></details>'


def table(rs, head=True, cls=""):
    out = [f'<div class="tw"><table class="{cls}">']
    for k, r in enumerate(rs):
        tag = "th" if head and k == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>")
    out.append("</table></div>")
    return "".join(out)


def sec_head(n, eyebrow, h, lead=""):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="sec-head"><span class="eyebrow"><b>{n:02d}</b> {eyebrow}</span><h2>{h}</h2>{lead_html}</div>'


def vslug(v):
    return re.sub(r"[^a-z]+", "-", text(v).lower()).strip("-")


GRADE_CLS = {"Strong": "g-strong", "Medium": "g-med", "Weak": "g-weak"}

# ---------- sections ----------
out = []

# hero
hero = f"""
<section class="cover" id="top">
  <span class="eyebrow">Case study</span>
  <h1>{title.replace('HDFC Bank AI case study:', 'HDFC Bank:')}</h1>
  <p class="cover-sub">Where AI can help HDFC Bank reach its five-year goals, which use cases matter most, what AI changes in each, and how the work could be sequenced.</p>
  <div class="keyfig">
    <div><span class="k-num">+1.3%</span><span class="k-lab">AI could add about 1.3% to the bank's yearly income</span></div>
    <div><span class="k-num">~2,700</span><span class="k-lab">full-time jobs' worth of contact-centre time saved by AI</span></div>
    <div><span class="k-num">2×</span><span class="k-lab">output per employee needed in five years. The last five years gave 1.45×</span></div>
  </div>
</section>"""
out.append(hero)

# 1 summary
cards = "".join(
    f'<div class="card sum"><span class="idx">{i+2:02d}</span><h3>{t}</h3><p>{b}</p></div>'
    for i, (t, b) in enumerate(summary_cards)
)
goal_pills = "".join(f'<span class="pill">{g}</span>' for g in goals_pills)
out.append(f"""
<section id="summary" class="sec">
{sec_head(1, "Summary", "The case in five points")}
<div class="card sum wide"><span class="idx">01</span><h3>HDFC's goals for the next five years</h3><p>The bank's main aim is to increase profits from its current assets. Five goals sit under that:</p><div class="pills">{goal_pills}</div></div>
<div class="grid g2">{cards}</div>
</section>""")

# 2 goals
gcards = []
for k, r in enumerate(goal_rows):
    name = text(r[0])
    tgt = r[2]
    star = " star" if k == 0 else ""
    gcards.append(
        f'<div class="card goal{star}"><span class="g-name">{name}</span>'
        f'<span class="g-kpi">{goal_kpi[k]}</span><span class="g-lab">{goal_kpi_label[k]}</span>'
        f'<div class="g-tgt"><span class="mini">Where management wants it</span>{tgt}</div>'
        + details(GOAL_MORE[k], f"<p>{r[1]}</p>")
        + "</div>"
    )
out.append(f"""
<section id="goals" class="sec">
{sec_head(2, "Goals", "HDFC's long-term goals", "One north star and five goals, with where the bank is today and where management wants it.")}
<div class="grid g3">{''.join(gcards)}</div>
</section>""")

# 3 verticals
mx = 5.0
bars = []
top = {text(r[1]) for r in prio}
for bi, (name, sc, dec) in enumerate(scores):
    sel = dec.startswith("Selected")
    bars.append(
        f'<div class="bar-row{" on" if sel else ""}" data-i="{bi}" tabindex="0" role="button" aria-label="How the {name} score was worked out"><span class="b-lab">{name}</span>'
        f'<span class="b-track"><span class="b-fill" style="width:{sc/mx*100:.1f}%"></span></span>'
        f'<span class="b-val">{sc:.2f}</span></div>'
    )
FIT = {
 "Virtual Care": ("About 23 crore calls, chats and messages reach the bank every year, in 12 languages. Most are routine questions such as blocking a card, checking a statement or loan status, and complaints rose 37% last year.",
                  "A voice assistant answers the routine questions in the customer's own language, so staff handle only the harder calls. While staff are on a call, AI shows the answer and writes the summary. It can also sort every complaint and check calls against the rules. Neev already has the first pieces in place.", ""),
 "Collections": ("When customers miss a payment, a huge number of early reminder calls have to go out, most of them following the same script. New RBI rules from 1 Jan 2027 also limit calling hours and require every call to be recorded and checked.",
                 "AI calls customers a few days after a missed payment, in their language and only in allowed hours. It asks when they will pay and sends a payment link. People keep the hard cases, such as customers in hardship, restructuring and legal recovery.", ""),
 "Retail assets and mortgages": ("Applicants drop out halfway, and loan files come back for missing or inconsistent papers. This slows down about ₹3.6 lakh crore of loans a year, and many of the documents are in regional languages.",
                 "AI reads salary slips, ID and property papers, including regional-language ones, and flags what is missing before a person looks at the file. It also calls applicants who drop off, within hours, and helps them finish. Credit decisions stay with people.", ""),
 "Payments and cards": ("HDFC has 26.3 million cards and adds about 1.4 million a quarter. Card spending is growing at 13%, but card balances only at 2.3%, and card complaints rose 24%.",
                 "AI makes a first-use call in the customer's language to set the PIN, switch on UPI on the card and explain fees. It can offer EMI on large purchases, with the customer's clear yes, and give dispute status by voice with a ticket number straight away.", ""),
 "Branch banking": ("Branch banking owns the goal of bringing in more savings and current account money. About 80% of deposits come through 9,706 branches, half of them semi-urban or rural, and relationship managers lose time to admin work.",
                 "AI calls new account holders in their language in the first weeks, to help set up salary credit and UPI, and flags falling balances. A branch assistant gives staff a short brief on each customer, and they dictate notes in their own language. Selling, cash and KYC exceptions stay with people.",
                 "Least proven of the five: no bank has yet shown AI bringing in more deposits."),
}
pcards = []
for k, r in enumerate(prio):
    nm = text(r[1])
    prob, fit, caveat = FIT[nm]
    pcards.append(
        f'<div class="card prio"><div class="p-top"><span class="rank">{text(r[0])}</span><span class="score">{text(r[2])}<small>/5</small></span></div>'
        f'<h3>{nm}</h3>'
        f'<div class="kv"><span class="mini">The problem</span><p>{prob}</p></div>'
        f'<div class="kv"><span class="mini">How AI fits</span><p>{fit}</p></div>'
        + (f'<p class="caveat">{caveat}</p>' if caveat else "")
        + '<div class="chips"><span class="mini">Bank goals</span>'
        + "".join(f'<span class="chip">{g.strip()}</span>' for g in text(r[4]).split(","))
        + "</div></div>"
    )
w_html = '<div class="rubric">' + "".join(
    f'<div class="rb"><div class="rb-t"><b>{Q_TITLES[i]}</b><span class="rb-w">{Q_WEIGHTS[i]}%</span></div><p>{Q_TEXT[i]}</p><span class="rb-bar"><i style="width:{Q_WEIGHTS[i]*4}%"></i></span></div>'
    for i in range(5)) + '</div>'
lo_html = "".join(
    f'<div class="lo"><div class="lo-h"><b>{n}</b><span class="score sm">{sc}</span></div><p>{t}</p></div>'
    for n, sc, t in left_out
)
out.append(f"""
<section id="verticals" class="sec">
{sec_head(3, "Where AI fits", "Five business verticals where AI makes the most sense", "Twelve business verticals were marked out of 5 on five weighted questions. The five with the highest scores are the priority list.")}
{details("How the scoring worked", f'<p>{s3_intro[0]}</p>{w_html}<p>{s3_intro[1]}</p>')}
<div class="card chart"><div class="c-head"><span class="mini">Score out of 5</span><span class="legend"><i class="dot on"></i>Chosen<i class="dot"></i>Not chosen</span></div><p class="hint">Hover over or click any bar to see how its score was worked out.</p>{''.join(bars)}<div class="pop" id="pop" role="dialog" aria-live="polite"></div></div>
<div class="grid g3">{''.join(pcards)}</div>
{details("Why the other seven were left out", f'<div class="grid g2 tight">{lo_html}</div>')}
</section>""")

# 4 use cases
verticals = []
for _, cs in groups:
    for c in cs:
        for v in re.split(r"\s+and\s+(?=[A-Z])", text(c["vertical"])):
            if v not in verticals:
                verticals.append(v)
tab_btns, panels = [], []
for gi, (gt, cs) in enumerate(groups):
    short = ["Replaces a manual task", "Supports staff", "Starts new work"][gi]
    tab_btns.append(f'<button class="tab{" on" if gi==0 else ""}" data-tab="t{gi}">{short}<span class="count">{len(cs)}</span></button>')
    cc = []
    for c in cs:
        vs = " ".join("v-" + vslug(v) for v in re.split(r"\s+and\s+(?=[A-Z])", text(c["vertical"])))
        head = c["headline"] or ("Counted elsewhere" if re.search(r"Counted|Included", text(c["impact"])) else "Not counted in totals")
        hcls = "big" if c["headline"] else "muted"
        body = (
            f'<div class="kv"><span class="mini">Impact</span><p>{c["impact"]}</p></div>'
            + (f'<div class="kv"><span class="mini">Cost</span><p>{re.sub(r"^<i>(Cost[^<]*)</i>", r"<b>\1</b>", c["cost"])}</p></div>' if c["cost"] else "")
            + f'<div class="kv"><span class="mini">Evidence</span><p>{c["evidence"]}</p></div>'
            + f'<div class="kv"><span class="mini">How Sarvam fits</span><p>{c["sarvam"]}</p></div>'
            + f'<div class="kv"><span class="mini">Bank goal</span><p>{c["goal"]}</p></div>'
        )
        cc.append(
            f'<div class="card uc {vs}"><div class="uc-top"><span class="vchip">{c["vertical"]}</span><span class="grade {GRADE_CLS[c["grade"]]}">{c["grade"]} evidence</span></div>'
            f'<h3>{c["metric"]}</h3><p class="uc-change">{c["changes"]}</p>'
            f'<div class="uc-impact {hcls}"><span class="mini">Impact a year</span><span>{head}</span></div>'
            + details("Impact, cost and evidence", body)
            + "</div>"
        )
    panels.append(f'<div class="panel{" on" if gi==0 else ""}" id="t{gi}"><p class="panel-lead">{gt}</p><div class="grid g2">{"".join(cc)}</div></div>')
filters = '<button class="fchip on" data-v="all">All verticals</button>' + "".join(
    f'<button class="fchip" data-v="v-{vslug(v)}">{v}</button>' for v in verticals
)
out.append(f"""
<section id="use-cases" class="sec">
{sec_head(4, "Use cases", "What AI changes in each business vertical, and what it costs", "AI is used in three ways. Pick one, filter by vertical, and open any card for the working.")}
<div class="tabs">{''.join(tab_btns)}</div>
<div class="filters">{filters}</div>
{''.join(panels)}
{details("How to read these cards", ''.join(f'<p>{p}</p>' for p in s4_paras).replace(' More detail per vertical is in Appendix A.', ''))}
</section>""")

# 6 sequence
qcards = "".join(f'<div class="card q"><span class="idx">{i+1}</span><p>{q}</p></div>' for i, q in enumerate(qs))
pc = []
spans = [(0.75, 2), (1, 3), (3, 5)]  # FY27..FY31 → 0..5
for k, p in enumerate(phases):
    it = "".join(
        f'<li><b>{i["name"]}</b> <span class="grey">· {i["vert"]}</span>'
        + details("What happens and why now", f'<p>{i["what"]}</p><p><span class="mini">Why now</span> {i["why"]}</p>', "inline")
        + "</li>"
        for i in p["items"]
    )
    pc.append(
        f'<div class="card phase p{k+1}"><span class="eyebrow"><b>{p["name"]}</b></span><h3>{p["sub"][0].upper()+p["sub"][1:]}</h3>'
        f'<ul class="ph-list">{it}</ul><div class="check"><span class="mini">Checkpoint</span><p>{re.sub(r"^<b>.*?</b>\s*", "", p["check"])}</p></div></div>'
    )
GSHORT = ["Groundwork, and start where AI pays", "Talk to customers at scale", "AI that completes tasks; smaller towns"]
gantt_rows = "".join(
    f'<div class="g-row"><span class="gt-lab">{p["name"].split(" (")[0]}<small>{p["name"].split(" (")[1].rstrip(")") if " (" in p["name"] else ""}</small></span><span class="g-track"><span class="g-bar p{k+1}" style="left:{a/5*100:.1f}%;width:{(b-a)/5*100:.1f}%" title="{GSHORT[k]}">{GSHORT[k]}</span></span></div>'
    for k, (p, (a, b)) in enumerate(zip(phases, spans))
)
years = "".join(f"<span>FY{y}</span>" for y in range(27, 32))
blocks_html = "".join(f'<div class="lo"><b>{text(b[0])}</b><p>{b[1]}</p></div>' for b in blocks)
deps_html = "".join(f"<li>{d}</li>" for d in deps)
out.append(f"""
<section id="sequence" class="sec">
{sec_head(5, "Prioritization", "How the work should be sequenced, FY27–FY31", order_rule)}
<div class="grid g4">{qcards}</div>
<div class="card chart"><div class="gantt"><div class="g-years"><span></span><div>{years}</div></div>{gantt_rows}</div></div>
<div class="grid g3 phases">{''.join(pc)}</div>
{details("How the verticals depend on each other", f'<ul>{deps_html}</ul>')}
{details("Building blocks that several verticals share", f'<div class="grid g2 tight">{blocks_html}</div>')}
</section>""")

# 7 stack
lay = "".join(
    f'<div class="layer"><div class="l-name">{text(l[0])}</div><div class="l-hdfc"><span class="mini">HDFC has</span>{l[1]}</div><div class="l-sarvam"><span class="mini">Sarvam component</span>{l[2]}</div></div>'
    for l in reversed(layers)
)
out.append(f"""
<section id="stack" class="sec">
{sec_head(6, "Stack", "The Sarvam stack, and how it works with Neev", text(s7_intro))}
<div class="layers">{lay}</div>
</section>""")

# 8 industry
bk = "".join(
    f'<div class="card bank"><h3>{text(b[0])}</h3><p>{re.sub(r"<span class=.grey.>.*?</span>", "", b[1])}</p><span class="src">{text(re.search(r"<span class=.grey.>(.*?)</span>", b[1]).group(1)).strip("()")}</span></div>'
    for b in banks
)
hd = "".join(
    f'<div class="card dir"><h3>{text(re.match(r"<b>(.*?)</b>", h[0]).group(1)).rstrip(".")}</h3><p>{re.sub(r"^<b>.*?</b>\s*", "", h[0])}</p>'
    + details("Examples, and what it could mean for HDFC", f'<p>{h[1]}</p><p><span class="mini">For HDFC</span> {h[2]}</p>')
    + "</div>"
    for h in heading
)
ll = "".join(f"<li>{l}</li>" for l in lowlights)
out.append(f"""
<section id="industry" class="sec">
{sec_head(7, "Industry", "How the industry uses AI", "Measured results from banks in India and abroad, the setbacks, and where things are heading.")}
<div class="grid g4">{bk}</div>
<div class="card low"><span class="mini">Some lowlights</span><ul>{ll}</ul></div>
<h3 class="sub">Where the industry is heading, 2026–28</h3>
<div class="grid g3">{hd}</div>
</section>""")

# 9 risks
rk = []
for r in risks:
    m = re.match(r"<b>(.*?)</b>\s*(.*)", r[0], re.S)
    rk.append(
        f'<div class="card risk"><h3>{text(m.group(1)).rstrip(".")}</h3><div class="rule">{r[1]}</div>'
        + details("What can go wrong", f"<p>{m.group(2)}</p>")
        + "</div>"
    )
out.append(f"""
<section id="risks" class="sec">
{sec_head(8, "Risks", "Risks, and the hard rules for each", text(s9_intro))}
<div class="grid g3">{''.join(rk)}</div>
</section>""")

# appendix
app = appendix_html().replace(' class="pb"', "", 1)
app = re.sub(r"<table>(.*?)</table>", r'<div class="tw"><table>\1</table></div>', app, flags=re.S)
parts = [p for p in re.split(r"(?=<h2>)", app) if p.strip()]
app_html = "".join(
    details(text(re.match(r"<h2>(.*?)</h2>", p).group(1)), re.sub(r"^<h2>.*?</h2>", "", p), "app")
    for p in parts
)
out.append(f"""
<section id="appendix" class="sec">
<div class="sec-head"><span class="eyebrow"><b>A–F</b> Appendix</span><h2>Appendix</h2><p class="lead">Vertical-by-vertical detail, scoring, assumptions, HDFC figures, rules and sources.</p></div>
{app_html}
</section>""")

NAV = [("summary", "Summary"), ("goals", "Goals"), ("verticals", "Verticals"), ("use-cases", "Use cases"),
       ("sequence", "Sequence"), ("stack", "Stack"), ("industry", "Industry"),
       ("risks", "Risks"), ("appendix", "Appendix")]
nav = "".join(f'<a href="#{i}"><b>{("%02d" % (k+1)) if i != "appendix" else "A–F"}</b>{t}</a>' for k, (i, t) in enumerate(NAV))

DL_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/></svg>'
DOC_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>'

CSS = (ROOT / "web_style.css").read_text() if (ROOT / "web_style.css").exists() else ""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1280">
<title>{title}</title>
<meta name="description" content="Where AI fits HDFC Bank's five-year plan: goals, five business verticals, use cases with impact and cost, value by FY31, sequencing FY27–FY31, the Sarvam stack, industry evidence and risks.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<header class="top">
  <a class="brand" href="#top">HDFC Bank</a><span class="spacer"></span>
  <div class="dl">
    <button class="icon-btn" id="dlbtn" aria-haspopup="true" aria-expanded="false" aria-label="Download PDFs">{DL_ICON}</button>
    <div class="menu" id="dlmenu" role="menu">
      <a role="menuitem" href="hdfc-ai-case-study-main.pdf" download>{DOC_ICON}<span><b>Case study</b><small>PDF · 6 pages</small></span></a>
      <a role="menuitem" href="hdfc-ai-case-study-appendix.pdf" download>{DOC_ICON}<span><b>Appendix</b><small>PDF · 5 pages</small></span></a>
    </div>
  </div>
</header>
<div class="layout">
<aside class="toc"><span class="mini">Contents</span><nav class="nav">{nav}</nav></aside>
<main>
{''.join(out)}
<footer><span>As of 13 Dec 2026.</span><a href="#top">Back to top ↑</a></footer>
</main>
</div>
<script>
const SCORES={json.dumps([dict(name=n, total=sc, chosen=d.startswith("Selected"), outcome=d, q=score_q[i]) for i,(n,sc,d) in enumerate(scores)])};
const QT={json.dumps(Q_TITLES)};
const QW={json.dumps(Q_WEIGHTS)};
{(ROOT / "web_script.js").read_text() if (ROOT / "web_script.js").exists() else ""}
</script>
</body>
</html>
"""
(ROOT / "web" / "index.html").write_text(page)
print("wrote web/index.html", len(page))
