"""Impact model and unit economics for the HDFC Bank AI case study.

Every input is tagged D (disclosed by HDFC), E (external evidence / price list) or A (assumption).
Outputs: model/out.json, used by the site and the PDF so both show the same numbers.
Units: Rs crore unless stated. 1 crore = 10 million. 1 lakh crore = 1,000 bn.
"""
import json, os

CASES = ("low", "base", "high")

# ---------------------------------------------------------------- inputs
I = {
    # HDFC disclosed (Q2 FY27 deck / FY26 annual report)
    "deposits_bn": 33274,             # D  Sep'26
    "casa_ratio": 0.32,               # D
    "new_liab_rel_mn_yr": 6.8,        # D  1.7 mn in Q2 FY27 x 4
    "retail_disb_cr_yr": 360000,      # D  >Rs 90,000 cr in Q2 FY27 x 4
    "slippage_cr_yr": 24800,          # D  Rs 62 bn in Q4 FY26 x 4
    "new_cards_mn_yr": 5.6,           # D  1.4 mn in Q2 FY27 x 4
    "net_revenue_fy26_cr": 191219,    # D
    "pat_fy26_cr": 74671,             # D
    "total_assets_cr": 4577800,       # D  Rs 45,778 bn
    "opex_fy26_cr": 72660,            # D
    "virtual_interactions_cr": 23,    # D  ~23 crore virtual-channel interactions FY26

    # Sarvam list prices (E, sarvam.ai/api-pricing, Dec 2026)
    "voice_agent_per_min": 3.25,      # E  Rs 3.00-3.50/min, models included (Pro tier)
    "telephony_per_min": 0.40,        # A  bank's own SIP/telephony
    "stt_batch_diar_per_min": 0.59,   # E  Saaras v4 batch with diarisation
    "extract_per_page": 1.75,         # E  Extract Rs 1.00-2.50/page (midpoint)
}

# assumptions with low/base/high
A = {
    # Unit 1 Branch banking (CASA)
    "casa_spread": (0.035, 0.040, 0.045),        # A  term-deposit cost minus CASA cost
    "casa_pp_from_ai": (0.004, 0.0075, 0.012),   # A  share of the ~6 pp CASA gap AI contributes by FY31
    # Unit 2 Virtual Care
    "agent_contacts_cr": (8, 10, 12),            # A  agent-handled contacts a year (of ~23 cr interactions)
    "human_cost_per_min": (8, 10, 12),           # A  fully loaded agent minute (salary, seat, tech, supervision, QA)
    "aht_min": (5, 5, 5),                        # A  human handle time
    "containment": (0.25, 0.35, 0.45),           # A  share of agent-handled contacts the voice agent fully resolves
    "aht_cut": (0.10, 0.15, 0.20),               # A  agent-assist cut in handle time on the rest
    # Unit 3 Collections
    "retail_share_slippage": (0.60, 0.60, 0.60), # A
    "slippage_cut": (0.02, 0.04, 0.06),          # A  fewer early-bucket accounts rolling to NPA
    "lgd": (0.55, 0.65, 0.75),                   # A  loss on an avoided slippage
    "telecollect_spend_cr": (300, 400, 500),     # A  early-bucket calling spend (agency + in-house)
    "telecollect_cut": (0.25, 0.35, 0.45),       # E  BCG: AI collections 30-40% cheaper
    # Unit 4 Retail assets
    "disb_uplift": (0.01, 0.02, 0.03),           # A  extra disbursement from drop-off recovery and faster TAT
    "book_multiple": (2.5, 2.5, 2.5),            # A  years of extra disbursement still on book at FY31
    "net_margin": (0.020, 0.025, 0.030),         # A  NII after credit cost on that book
    "loan_files_cr": (0.8, 1.0, 1.2),            # A  retail loan files a year
    "doc_cost_per_file": (300, 400, 500),        # A  manual document handling per file (Rs)
    "doc_cut": (0.25, 0.35, 0.45),               # A  saving from extraction + first-time-right
    # Unit 5 Cards
    "activation_lift": (0.03, 0.06, 0.09),       # A  extra new cards active by day 90
    "rev_per_active_card": (3000, 4000, 5000),   # A  net revenue per active card a year (Rs)
    "cohorts_on_book": (2.5, 2.5, 2.5),          # A  activated cards from ~3 cohorts still active at FY31
    # AI running costs (bank-wide, a year at FY31 scale)
    "outbound_ai_min_cr": (15, 25, 35),          # A  crore minutes of outbound AI calls (collections, CASA, cards, leads)
    "qa_min_cr": (40, 50, 60),                   # A  crore minutes transcribed for 100% QA
    "pages_cr": (8, 10, 12),                     # A  crore document pages extracted
    "platform_fixed_cr": (60, 80, 100),          # A  GPUs for on-prem 105B, Neev integration, evaluation and model-risk team
}

def pick(name, i):
    return A[name][i]

def run(i):
    g = lambda n: pick(n, i)
    out = {}
    # Unit 1: CASA. Value of extra CASA replacing term deposits.
    casa_cr = I["deposits_bn"] * 100 * g("casa_pp_from_ai") * g("casa_spread")  # bn -> cr is x100
    out["branch"] = round(casa_cr)
    # Unit 2: Virtual Care. Gross saving; AI run cost netted in total below.
    v = g("agent_contacts_cr"); cpc = g("human_cost_per_min") * g("aht_min"); c = g("containment")
    ai_cost_contained = 3 * (I["voice_agent_per_min"] + I["telephony_per_min"])
    vc = v * c * (cpc - ai_cost_contained) + v * (1 - c) * cpc * g("aht_cut")
    out["service"] = round(vc)
    # Unit 3: Collections
    credit = I["slippage_cr_yr"] * g("retail_share_slippage") * g("slippage_cut") * g("lgd")
    cost = g("telecollect_spend_cr") * g("telecollect_cut")
    out["collections"] = round(credit + cost)
    out["collections_credit"] = round(credit); out["collections_cost"] = round(cost)
    # Unit 4: Retail assets
    nii = I["retail_disb_cr_yr"] * g("disb_uplift") * g("book_multiple") * g("net_margin")
    ops = g("loan_files_cr") * 1e7 * g("doc_cost_per_file") * g("doc_cut") / 1e7
    out["retail"] = round(nii + ops)
    out["retail_nii"] = round(nii); out["retail_ops"] = round(ops)
    # Unit 5: Cards
    cards = I["new_cards_mn_yr"] * 1e6 * g("activation_lift") * g("cohorts_on_book") * g("rev_per_active_card") / 1e7
    out["cards"] = round(cards)
    # AI running costs (outbound + QA + docs + fixed); inbound voice cost already netted in service
    run_cost = (g("outbound_ai_min_cr") * (I["voice_agent_per_min"] + I["telephony_per_min"])
                + g("qa_min_cr") * I["stt_batch_diar_per_min"] * 1.2   # +20% for LLM scoring
                + g("pages_cr") * I["extract_per_page"]
                + g("platform_fixed_cr"))
    out["run_cost"] = round(run_cost)
    gross = out["branch"] + out["service"] + out["collections"] + out["retail"] + out["cards"]
    out["gross"] = gross
    out["net"] = gross - out["run_cost"]
    out["net_pct_revenue"] = round(100 * out["net"] / I["net_revenue_fy26_cr"], 2)
    post_tax = out["net"] * 0.75
    out["pat_uplift_pct"] = round(100 * post_tax / I["pat_fy26_cr"], 1)
    out["roa_bps"] = round(1e4 * post_tax / I["total_assets_cr"], 1)
    # capacity freed in Virtual Care (agent FTE): minutes saved / productive minutes per agent-year
    mins = v * 1e7 * (c * g("aht_min") + (1 - c) * g("aht_min") * g("aht_cut"))
    out["vc_fte"] = round(mins / (1400 * 60), -2)
    return out

results = {k: run(i) for i, k in enumerate(CASES)}

# ramp to FY31 run-rate, for cumulative value FY27-FY31
ramp = {"FY27": 0.05, "FY28": 0.25, "FY29": 0.55, "FY30": 0.80, "FY31": 1.0}
for k in CASES:
    results[k]["cumulative_net"] = round(sum(results[k]["net"] * r for r in ramp.values()))

# ---------------------------------------------------------------- unit economics
# per-unit cost today vs with AI, base case. type: replace / augment / expand
va_min = I["voice_agent_per_min"] + I["telephony_per_min"]
hum_min = 10

def bot_cost_per_call(contain, bot_min=3, fail_bot_min=1.5, human_min=5):
    return contain * bot_min * va_min + (1 - contain) * (fail_bot_min * va_min + human_min * hum_min)

# break-even containment for inbound service: bot-routed cost == all-human cost
be = None
for x in range(0, 101):
    if bot_cost_per_call(x / 100) <= 5 * hum_min:
        be = x; break

UE = [
  {"id": "service", "unit": "Virtual Care", "use": "Inbound voice agent for routine requests", "type": "Replace",
   "unit_of_work": "per call routed (bot or human finishes it)",
   "today": 5 * hum_min, "ai": round(bot_cost_per_call(0.6), 1),
   "basis_today": "5 min x Rs 10/min fully loaded agent",
   "basis_ai": "Bot resolves 60% of calls routed to it (3 min x Rs 3.65); the other 40% cost 1.5 bot min + a 5 min human call",
   "test": f"Pays only if the bot fully resolves at least {be}% of the calls routed to it",
   "passes": True},
  {"id": "collections", "unit": "Collections", "use": "Early-overdue (1-30 days) reminder and promise-to-pay calls", "type": "Replace",
   "unit_of_work": "per connected call",
   "today": 30, "ai": round(2 * va_min + 0.15 * 3 * 8, 1),
   "basis_today": "Agency or in-house tele-caller, about 3 min talk plus dialling, Rs 8-10/min",
   "basis_ai": "2 min x Rs 3.65; 15% handed to a human for 3 min at Rs 8/min",
   "test": "AI cost per connected call below the agency cost, and promise-to-pay kept rate at least at human parity (IDFC FIRST reports 0.7-1.0x human productivity)",
   "passes": True},
  {"id": "retail", "unit": "Retail assets", "use": "Document reading and completeness check for loan files", "type": "Replace",
   "unit_of_work": "per loan file",
   "today": 400, "ai": round(25 * I["extract_per_page"] + 0.2 * 20 * 7, 0),
   "basis_today": "About 60 min of ops time at ~Rs 7/min (Rs 400 a file)",
   "basis_ai": "25 pages x Rs 1.75 (Sarvam Extract) + 20% of files need a 20 min human review",
   "test": "AI cost per file below manual cost, with field accuracy validated on HDFC files before the maker step is removed",
   "passes": True},
  {"id": "qa", "unit": "Virtual Care, Collections", "use": "Checking every call for conduct and mis-selling", "type": "Expand",
   "unit_of_work": "per call checked",
   "today": 50, "ai": round(4 * I["stt_batch_diar_per_min"] * 1.2, 1),
   "basis_today": "A human QA reviewer: about 7 min per call at ~Rs 7/min; today only a 1-3% sample is checked",
   "basis_ai": "4 min call transcribed with diarisation (Rs 0.59/min) + scoring (+20%)",
   "test": "Per call, AI is far cheaper than a human check. But total spend rises because coverage goes from a sample to 100%; justified by the 1 Jan 2027 recording rules, complaint-triggered number suspension under TRAI rules, and penalties",
   "passes": None},
  {"id": "cards", "unit": "Cards", "use": "First-use and activation calls to new cards", "type": "Expand",
   "unit_of_work": "per new card called",
   "today": 0, "ai": round(3 * va_min, 1),
   "basis_today": "Not done at scale today (no current cost to beat)",
   "basis_ai": "One 3 min call per new card",
   "test": "",
   "passes": None},
  {"id": "branch", "unit": "Branch banking", "use": "Activation calls to new savings accounts and home-loan customers", "type": "Expand",
   "unit_of_work": "per account called",
   "today": 0, "ai": round(2 * 3 * va_min, 1),
   "basis_today": "Not done at scale today",
   "basis_ai": "Two 3 min calls per account",
   "test": "",
   "passes": None},
  {"id": "leads", "unit": "Retail assets", "use": "Calling loan applicants who dropped off", "type": "Expand",
   "unit_of_work": "per drop-off called",
   "today": 0, "ai": round(2 * 3 * va_min, 1),
   "basis_today": "Partly done by human tele-sales; HDFC says voice bots for this are under implementation",
   "basis_ai": "Two 3 min calls per drop-off",
   "test": "",
   "passes": None},
  {"id": "assist", "unit": "Virtual Care, Branch banking", "use": "Agent assist and branch assistant", "type": "Augment",
   "unit_of_work": "per staff member a month",
   "today": 0, "ai": 1000,
   "basis_today": "Staff time spent searching, note-taking and summarising",
   "basis_ai": "Assumed Rs 500-1,500 a month per user for on-prem model inference and speech",
   "test": "30 minutes a day saved is worth ~Rs 5,500 a month at Rs 500/hr; passes only if that time is moved to selling or serving, not absorbed",
   "passes": True},
]
# break-even uplifts for expand cases
be_cards = (I["new_cards_mn_yr"] * 1e6 * 3 * va_min) / A["rev_per_active_card"][1]
UE[4]["test"] = (f"Break-even: calling all ~{I['new_cards_mn_yr']:.1f} mn new cards a year costs about Rs {I['new_cards_mn_yr']*1e6*3*va_min/1e7:.0f} crore; "
                 f"it pays if it activates {be_cards:,.0f} more cards ({100*be_cards/(I['new_cards_mn_yr']*1e6):.2f} pp of new cards) at Rs 4,000 a year each")
be_casa = (I["new_liab_rel_mn_yr"] * 1e6 * 6 * va_min) / (30000 * A["casa_spread"][1])
UE[5]["test"] = (f"Break-even: calling all ~{I['new_liab_rel_mn_yr']} mn new relationships twice costs about Rs {I['new_liab_rel_mn_yr']*1e6*6*va_min/1e7:.0f} crore; "
                 f"it pays if {be_casa:,.0f} more accounts ({100*be_casa/(I['new_liab_rel_mn_yr']*1e6):.2f} pp) hold Rs 30,000 more in CASA, worth Rs 1,200 a year each")
UE[6]["test"] = ("Break-even: at about Rs 22 per drop-off called, one converted Rs 4 lakh personal loan (~Rs 10,000 a year net) "
                 "covers ~450 calls, so conversion must exceed ~0.2%")

out = {"inputs": I, "assumptions": A, "results": results, "ramp": ramp,
       "unit_economics": UE, "breakeven_containment_pct": be}
os.makedirs(os.path.dirname(__file__) or ".", exist_ok=True)
with open(os.path.join(os.path.dirname(__file__), "out.json"), "w") as f:
    json.dump(out, f, indent=1)

for k in CASES:
    r = results[k]
    print(k, {x: r[x] for x in ["branch", "service", "collections", "retail", "cards", "gross", "run_cost", "net", "net_pct_revenue", "pat_uplift_pct", "roa_bps", "vc_fte", "cumulative_net"]})
print("collections split base", results["base"]["collections_credit"], results["base"]["collections_cost"])
print("retail split base", results["base"]["retail_nii"], results["base"]["retail_ops"])
print("breakeven containment %", be)
for u in UE:
    print(u["id"], u["type"], "today", u["today"], "ai", u["ai"], "|", u["test"][:150])
