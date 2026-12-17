# HDFC Bank AI case study - Thread 02: Unit KPIs, driver trees and AI fit

Prepared 13 Dec 2026. Scope: for each of 12 candidate units - what it is measured on, what drives those measures, how well the work suits AI. Other threads cover HDFC priorities, peer AI cases, and Sarvam/regulation.

Conventions
- [S#] = source in the Sources section. "Not found" means I searched and could not find a citable figure. Nothing is estimated unless labelled.
- "JUDGEMENT" marks my opinion. "CALC" marks arithmetic I did on cited numbers.
- Evidence quality: Tier A = bank/regulator primary (or a primary read through text extraction); Tier B = reputable press quoting RBI/bureaus; Tier C = vendor or blog material (indicative only). Tier C is flagged wherever used.
- FY26 = Apr 2025-Mar 2026; FY27 = Apr 2026-Mar 2027. HDFC figures are standalone unless noted.

## 0. HDFC Bank baseline used across units (all Tier A unless noted)

| Item | Value | Source |
|---|---|---|
| Branches (31 Mar 2026) | 9,689 in 4,175 cities/towns; 50.2% in semi-urban + rural. Chart split: Metro 29%, Urban 21%, Semi-urban 33%, Rural 17% (my reading of chart text). Net adds FY26: 234 (9,689 - 9,455, CALC) | [S1][S4] |
| Customers | ~100.6 million (Mar 2026), up from 71 mn (Mar 2022) | [S4][S1] |
| Deposits / CASA | Deposits Rs 31,053 bn; current Rs 3,545 bn + savings Rs 7,058 bn = CASA Rs 10,603 bn = 34% (CALC, matches reported 34%). CASA was 38% in Sep'23 | [S1] |
| Deposits per branch | about Rs 3.2 bn (Rs 320 crore) average across all deposits (CALC 31,053/9,689). Retail is ~82% of average deposits; "branch-driven" ~80% of deposits (mgmt) | [S1][S2] |
| Advances under management | Rs 30,573 bn: Retail 16,149 (53%): mortgage 8,887 (29%), retail assets 7,263 (24%); Small & mid-market 6,316 (21%): business banking 4,594 (15%), commercial transport 1,722 (6%); Corporate & other wholesale 8,108 (26%) | [S1] |
| Segment growth YoY (Mar'26) | Retail +6.5%, mortgage +6.3%, retail assets +6.7%, business banking +20.0%, commercial transport +10.1%, corporate +13.0% | [S1] |
| Later growth (Sep'26) | Business banking +23.5% YoY; corporate +16.4% YoY; EOP loans +11.2% | [S2][S3] |
| Efficiency | Core cost-to-income 39.9% in Q4 FY26 (40.6% a year earlier); FY26 reported 38.0% incl. transaction gains; cost-to-assets ~1.9% (Q4 FY26 chart) and ~1.73-1.74% per Q2 FY27 call. Q4 FY26 opex Rs 184.8 bn of which staff Rs 63 bn (34%, CALC) | [S1][S2][S5] |
| Asset quality | GNPA 1.15% (ex-agri 0.91%) Mar'26; 1.11% Sep'26; credit cost 44 bps Q2 FY27. Q4 FY26 slippages Rs 62 bn, upgrades+recoveries Rs 46 bn, write-offs Rs 27 bn | [S1][S2] |
| People | 211,178 staff (down 3,343 YoY); non-supervisory staff down 8,153 to 162,797; middle mgmt up to 10,411, junior mgmt to 37,708; attrition 23.1% (22.6% in FY25) | [S5][S6] |
| Credit cards | 26.3 mn cards in force (Mar 2026), largest issuer; ~21-22% of system new issuance (Q4 FY26 call); 1.4 mn new cards in Q2 FY27 (+~19% QoQ) | [S4][S2][S7] |
| Fee mix (Q4 FY26) | Payments ~32% of fees & commissions, third-party products ~25%, retail assets ~20%, retail liabilities ~17%, wholesale ~6% (label-to-value mapping inferred from chart text extraction; moderate confidence) | [S1] |
| Q2 FY27 operating signals | New liability relationships ~1.7 mn (+25% QoQ); savings accounts per branch per day +19% QoQ; core incremental deposits per branch per day 2.3x Q1; customer visits per resource per day ~+50% QoQ; product-delivery TAT -10-15%, service-delivery TAT -30%; AI collections bot, AI conversational banking and product-journey AI launched | [S2][S3] |
| Other | Retail CASA ratio "late 40s" (mgmt, not a disclosed figure); LCR 113% (range 110-120%); 5 AI use cases in production, 14 in development (FE B2B); in-house GenAI platform "Neev" (secondary) | [S2][S8][S9] |

Data conflict noted: one outlet says 546 branches were added in FY26; the bank's own chart arithmetic gives 234 net. I use 234.

---

## 1. Branch banking / retail liabilities (CASA, term deposits, ~9,700 branches)

### a. Objective and KPIs
Objective: gather stable, low-cost deposits and primary banking relationships cheaply, and cross-sell (cards, loans, third-party products).
KPIs a bank runs this unit on (typical metrics; JUDGEMENT on which are used):
1. CASA balance growth and CASA ratio. HDFC: 34% (Mar'26) vs 38% (Sep'23) [S1]; Q2 FY27 CASA growth ~10.8% YoY, retail CASA +11.2% [S2]. System: CASA ~36% in Jun 2025 vs 42%+ in Mar 2022 [S10].
2. New-to-bank liability relationships. HDFC ~1.7 mn in Q2 FY27 [S2].
3. Account activation / dormancy. Benchmark: RBI treats savings accounts as inoperative after 2 years with no transaction; ~142.8 mn PSB Jan Dhan accounts inoperative (Sep 2025); World Bank Findex says 35% of Indian account holders inactive (2021) [S11]. HDFC activation rate: not found.
4. Deposit per branch / incremental deposits per branch per day. HDFC ~Rs 320 crore per branch (CALC); incremental core deposits per branch per day 2.3x Q1 [S1][S2].
5. Cost per account / cost to serve; cost-to-income. HDFC cost-to-assets ~1.7-1.9% [S1][S2]. Cost per account: not found.
6. Cross-sell: retail-liabilities share of fees ~17%, third-party products ~25% [S1].

### b. Driver tree (top KPIs)
- CASA balance growth = (new accounts x activation within N days x balance build per active account) + (existing-account balance retention - leakage to FDs/MFs).
  - New accounts = branch/RM sourcing capacity (customer visits per RM per day, HDFC +~50% QoQ [S2]) x conversion of walk-ins/leads x digital onboarding completion.
  - Activation = first-transaction nudges, salary/UPI linkage, language-appropriate follow-up call within first 30 days.
  - Balance build = relationship depth (salary credit, auto-debit, cross-sell), proactive attrition/at-risk outreach as households shift to MFs/FDs [S10].
- Deposit per branch = productive RM headcount x accounts per RM x average balance; branch maturity curve (HDFC says nascent-market branches are "2-3 pp lower than our average market share") [S2].
- Cost per account = (staff + premises) / active accounts; falls if activation rises and servicing migrates to digital/voice.
AI-attachable drivers: lead scoring and call prioritisation for RMs, outbound onboarding/activation calls in the customer's language, RM copilot (customer brief, next best action), churn-risk outreach. AI cannot replace physical presence for cash, KYC exceptions, or senior customers who prefer branches.

### c. Work profile / AI fit
- Scale: 9,689 branches, 100.6 mn customers [S4]. Half the branches are semi-urban/rural [S4]; system: branch preference remains high in rural/semi-urban (an EY-CII survey reported >86% prefer visiting branches - secondary, via Business Standard; unverified) [S12].
- Nature: mixed - routine service enquiries, document collection (KYC), sales conversations, relationship work. Most sales judgement is human; follow-up, nudging and information tasks are routine.
- Language: branch customers in Tier 3-6 centres lean to regional languages; EY customer-experience study found about 51% of customers want more local-language staff/support [S13]. HDFC-specific language mix: not found.
- Data: strong (transactions, salary credits, balances). Customer harm if AI errs: moderate-low for outreach/nudges; higher for sales-led advice (mis-selling).
- System context: metros hold 54.7% of deposits but contributed 66.5% of incremental deposits (Q2 FY25) [S14]; deposit growth FY25: rural 10.1%, semi-urban 8.9%, urban 9.3%, metro 11.7% [S15].

### d. AI-fit score (1-5; JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 5 | CASA is Rs 10.6 trn; 1 pp of ratio is large funding-cost value; CASA slid 38%->34% |
| Share AI can do/assist | 3 | Outreach, activation, RM copilot feasible; sales closing and cash remain human |
| Data/measurability | 4 | Clear funnel metrics; activation rate not published but trackable internally |
| Regulatory/customer risk (5 = low risk) | 4 | Mostly nudges/service; mis-selling risk at the sale |
| Indian-language voice/document fit | 4 | Half the branches semi-urban/rural; KYC docs |

---

## 2. Retail assets (home loans, auto, two-wheeler, personal loans, gold loans)

### a. Objective and KPIs
Objective: grow secured and unsecured retail lending at acceptable credit cost and low acquisition/processing cost.
1. Disbursements / loan growth. HDFC retail AUM Rs 16,149 bn, +6.5% YoY; mortgage +6.3%; retail assets +6.7% (Mar'26) [S1]. Q2 FY27 retail disbursements >Rs 90,000 crore vs ~76,000 crore in Q1 [S2][S3].
2. Lead-to-disbursement conversion and turnaround time (TAT). HDFC: product-delivery TAT down 10-15% and service TAT down 30% in Q2 FY27; daily disbursal run rate +10-20% QoQ [S2][S3]. Market typical home-loan sanction 5-15 working days, up to ~30 days to disbursal; legal/technical property checks 7-14 working days are the bottleneck (blog sources, Tier C) [S16][S17]. KPMG PSB case: digital journeys cut lead-to-disbursement ~50% [S18].
3. Cost per file / cost to originate: not found.
4. First-time-right (FTR) / rework rate: not found (HDFC says AI improves TAT and FTR but gives no numbers [S8]).
5. Credit cost / early delinquency. HDFC GNPA 1.15% overall; credit cost 44 bps (Sep'26) [S1][S2]. System: unsecured (PL + cards) generate ~53% of retail slippages, ~76% at private banks (RBI FSR Dec 2025, via secondary) [S19]. CIBIL balance-level 90+ DPD: home ~0.9%, PL ~1.4%, cards ~2.0% (Sep 2024, older) [S20]; unverified aggregator view for Mar 2026: home 1.2%, PL 1.6%, cards 2.4% [S21].
6. Cross-sell / attach (insurance, cards) and pre-approved offer take-up. HDFC AI surfaced pre-approved limits via NetBanking/mobile/WhatsApp, cutting the customer's eligibility-search effort ~50% [S8].
7. Gold loans (growing segment): bank gold loans +73% YoY (Oct 2026), ~Rs 3.96 lakh crore of the Rs 15.31 lakh crore rise in retail credit Oct'25-Oct'26 (Capitalmind via press) [S22][S23]. RBI tiered LTV (up to 85% for small loans) from 1 Apr 2026 [S22].

### b. Driver tree
- Disbursements = leads x login rate x sanction rate x (1 - drop-off between sanction and disbursal).
  - Login rate = digital/assisted journey completion and document readiness at first contact.
  - Sanction rate = underwriting accuracy and data coverage (bureau, bank statement, GST/ITR, account aggregator).
  - Sanction-to-disbursal drop-off = TAT (document chasing, property legal/technical checks, valuation) x customer follow-up quality.
- TAT = queue time + document-completeness loops + verification time. FTR (documents correct first time) is the main lever: every rework loop adds days.
- Credit cost = underwriting quality x early-warning on deterioration x collections (see Unit 9).
AI-attachable drivers: document extraction and completeness check (income proofs, property papers, in regional-language documents), follow-up calls to customers for missing documents, pre-approved offer targeting, call-based income/employment verification, underwriting-assist summaries. Not attachable: final credit judgement and property title opinions (AI-assist only).

### c. Work profile / AI fit
- Volume: 53% of AUM; each home loan file is document-heavy (income, KYC, property, legal, valuation). Documents per file: not found.
- Nature: high document share, repetitive checking, repetitive customer follow-ups; judgement concentrated in credit and legal opinion.
- Language: gold loans, two-wheeler, PL in Tier 2-6 conducted largely in regional languages (JUDGEMENT; no cited split). Vernacular documents (state-specific land and property records) matter.
- Data: rich (bureau, bank transactions, device/app data).
- Risk: credit decisions need explainability and fairness controls (covered by the regulation thread); mis-extraction of an income figure causes credit loss, not customer harm directly.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 5 | Rs 16.1 trn, 53% of book, credit cost and TAT both move earnings |
| Share AI can do/assist | 4 | Document intake, verification, follow-ups, offer targeting |
| Data/measurability | 4 | TAT, FTR, conversion measurable; cost per file not published |
| Risk (5 = low) | 3 | Credit/fair-lending and rework risk; humans stay in loop |
| Language/doc fit | 5 | Vernacular documents and voice follow-ups in semi-urban borrowers |

---

## 3. Payments & cards (credit cards, consumer finance)

### a. Objective and KPIs
Objective: acquire cards at quality, drive spend and revolve profitably, keep delinquencies in check, and manage dispute/complaint load.
1. Cards in force and new issuance. HDFC 26.3 mn cards (Mar 2026) [S4]; ~22% share of cards in force (Jun 2026, press) [S24]; 1.4 mn new cards Q2 FY27 [S2]. Market cards in force ~123.8 mn (Sep 2026) [S25].
2. Activation rate. Not found for HDFC. A 2022 Business Standard column claimed >50% of Indian cards are not activated within 90 days (opinion; unverified, dated) [S26]. RBI rules deactivate cards unused for a year [S26].
3. Spend per card / market spend share. HDFC ~26-28% share of spend per mgmt (Apr 2026 call) and a record ~30% in March 2026 per press [S24]; spend per card HDFC Rs 23,800 vs industry ~Rs 16,769 (Sep/Jun 2026; Jefferies/press; unverified) [S27].
4. Revolve rate. Industry revolvers ~22-24%, down from 40-45% pre-pandemic (market report; SBI Cards 34% -> 22%) [S28]. HDFC revolve rate: not found.
5. Delinquency (30+/90+ DPD) and credit cost. Industry cards PAR 90+ moderated from ~15% (FY25) to ~8.9% (Q2 FY26) per JM Financial [S29] - note this differs sharply from CIBIL balance-level 90+ (~2.0-2.4% [S20][S21]); definitions differ, treat as not comparable. HDFC card-specific NPA: not found.
6. Complaints and disputes. Credit cards were the 2nd-largest ombudsman complaint category in FY25: 50,811 complaints at ORBIOs (+20.04%), ~17% of ORBIO's 2.96 lakh (CALC) [S30][S31]; disputed card transactions ~19.9% of card complaints in FY26 [S32].
7. Fee income. Payments ~32% of HDFC fees (Q4 FY26) [S1].

### b. Driver tree
- Card profitability = cards in force x activation x spend per active card x (interchange + revolve interest + fees) - credit loss - servicing cost.
  - New cards = lead quality x approval x issuance; 21-22% share of system issuance [S2].
  - Activation = first-use incentives, reminder calls in preferred language, instant virtual-card use.
  - Spend per active card = offers/targeting, merchant/UPI-on-card use, lifestyle/EMI conversions.
  - Revolve = bill reminders, EMI conversion offers, minimum-due counselling.
- 30+/90+ DPD roll = early-stage contact and payment reminder quality (see Unit 9).
- Cost per card = acquisition + servicing calls; dispute handling drives repeated calls and ombudsman complaints.
AI-attachable drivers: first-use activation calls, EMI/revolve conversions in conversational voice, dispute intake and status, reminder/collection calls, real-time fraud alerts. Cards is the unit with the richest transaction data and voice touchpoints.

### c. Work profile / AI fit
- Volume: 26.3 mn cards; heavy inbound (dispute, limit, statement, reward, fraud) and outbound (activation, reminders, collections) calls. Call volumes per month: not found.
- Nature: highly transactional and repetitive, with structured data; disputes need rule-based and evidence workflows.
- Language: card base skews urban/metro (JUDGEMENT), so English/Hindi dominate, but growth cohorts (Gen Z, Tier 2/3) and collections audiences are more multilingual. Share of non-English not found.
- Customer-harm risk: moderate-high (billing errors, mis-selling of EMI, harassment in collections). RBI complaint trends show cards are a pain point.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 5 | Payments is the single largest fee line (~32%); 26.3 mn cards |
| Share AI can do/assist | 4 | Activation, servicing, dispute intake, reminders all scriptable |
| Data/measurability | 5 | Full transaction and call outcomes; KPIs well defined |
| Risk (5 = low) | 3 | Billing/dispute errors and complaints; regulated conduct |
| Language/doc fit | 4 | Voice-heavy; multilingual in growth cohorts but base skews English/Hindi |

---

## 4. Commercial & rural banking (MSME, agri, semi-urban/rural)

### a. Objective and KPIs
Objective: grow business banking, commercial vehicle, MSME and agri lending with stable asset quality, build current accounts and priority-sector compliance.
1. Loan growth. HDFC business banking Rs 4,594 bn, +20.0% YoY (Mar'26), +23.5% (Sep'26); commercial transport Rs 1,722 bn, +10.1% [S1][S2]. Small & mid-market 21% of AUM [S1].
2. Current-account/float growth and CASA from business customers: HDFC current accounts Rs 3,545 bn (Mar'26) [S1].
3. Asset quality: HDFC GNPA 1.15% vs 0.91% ex-agri (agri is the stressed pocket); agri GNPA flat Jun-Sep'26 [S1][S2]. System MSME 90+ DPD ~1.8% (Mar 2026); unsecured business loans delinquency 7.2% (up 274 bps over 3 years) (SIDBI-CIBIL, via search summary; PDF not machine-readable here) [S33].
4. Priority-sector (PSL) targets: HDFC says it is "short by a few percentage points" on small and marginal farmer PSL targets [S2].
5. TAT for sanction (MSME/agri). Digital KCC pilot (< Rs 1.6 lakh): 4-6 weeks -> under 10 minutes [S34]; SBI claims 45-minute sanction for digital SME loans up to Rs 50 lakh using GST data [S35]. HDFC value: not found.
6. Cost to serve per customer, productivity per RM: not found.

### b. Driver tree
- Business loan growth = reachable MSME/agri customers x RM coverage and hit-rate x approval rate x speed of disbursal.
  - Reachability: ~41% of 8.7 crore registered MSMEs ever accessed formal credit [S33]; the new-to-credit share of commercial originations fell from 52% (FY23) to 42% (FY26) [S33].
  - Approval rate depends on alternative data (GST returns, bank statements, satellite/land records for agri).
  - Speed: digitised KCC and GST-based journeys.
- Asset quality = underwriting (cash-flow read) x early-warning from account behaviour x collection in local language.
AI-attachable drivers: cash-flow underwriting from GST/bank data, rural voice onboarding in local language, document handling (land records, invoices), early-warning scoring, RM productivity (visit planning). Weak spot: data thin, much of MSME/agri is informal.

### c. Work profile / AI fit
- Branch network: 50.2% semi-urban/rural [S4], so the customer base is substantially non-metro.
- Language: rural customers need vernacular; a Gnani blog attributes "only 36% of rural Indians comfortable in English or Hindi" to RBI (unverified, Tier C) [S36]; EY study: ~51% want local-language support [S13]. HDFC-specific: not found.
- Nature: field-led, relationship-heavy, documents in local languages; underwriting judgement matters.
- Risk: unsecured MSME stress rising (7.2%); farm lending carries social/regulatory sensitivity.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 5 | ~21% of AUM (S&MM) growing 17-23%; agri/PSL obligations |
| Share AI can do/assist | 3 | Underwriting and service assistable; origination is field-led |
| Data/measurability | 3 | Informal/thin data; improving through GST/AA/land-record APIs |
| Risk (5 = low) | 3 | Unsecured stress, farmer sensitivity, explainability |
| Language/doc fit | 5 | Highest vernacular share of any sales unit |

---

## 5. Wholesale / corporate banking

### a. Objective and KPIs
Objective: lend to large corporates and institutions at adequate risk-adjusted return, win flow business (cash management, trade, FX) and deposits.
1. Loan growth and share of wallet: HDFC corporate & other wholesale Rs 8,108 bn (26% of AUM), +13.0% YoY (Mar'26), +16.4% (Sep'26) [S1][S2].
2. RoRAC / risk-adjusted yield (older EIU commentary recommends RAROC pricing, 2018, via search summary) [S37]. HDFC value: not found.
3. Fee/flow income: wholesale ~6% of HDFC fees [S1]; wholesale deposits ~18% of average deposits [S1].
4. Credit quality: HDFC wholesale-specific GNPA: not found (the Q4 FY26 deck's segment chart could not be read reliably from extracted text).
5. Credit appraisal TAT, RM productivity (clients per RM): not found.
6. Trade finance: first-presentation discrepancy rate historically estimated ~70% globally by ICC; recent ICC brief says improvement was "limited" [S38].

### b. Driver tree
- Wholesale revenue = clients x wallet share x yield, where wallet share depends on RM coverage and speed of structuring/credit approval.
- Credit cost = underwriting quality + monitoring (early warning from borrower financials/news/GST).
AI-attachable drivers: credit memo drafting, financial-statement extraction, covenant/news monitoring, trade-document checking, RM meeting prep. All are English, document-based work with few customers (low volume).

### c. Work profile / AI fit
- Low volume, high ticket, judgement-heavy, English documents. Voice AI and Indic language fit minimal. Errors are costly (large exposure) but humans sign off.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 4 | 26% of AUM but thin spreads/fees (6% of fees) |
| Share AI can do/assist | 2 | Assist only; few customers, judgement-heavy |
| Data/measurability | 3 | Rich financials, but small samples and bespoke deals |
| Risk (5 = low) | 3 | Large-exposure errors; human control retained |
| Language/doc fit | 1 | English; no vernacular/voice story |

---

## 6. Private banking & wealth

### a. Objective and KPIs
Objective: gather and grow AUM from HNI/UHNI families; revenue from fees, third-party products, lending against assets.
1. AUM and net new money. HDFC private banking close to Rs 7 lakh crore across 86,000+ families (31 May 2026) [S39]; Wealth & Society puts wealth AUM at Rs 6.2 trn and ~93,000 families (Mar 2026) - scopes differ [S40].
2. Revenue per RM / AUM per RM: not found. Job postings show RM targets weighted to third-party product sales (40%) and banking (10%) [S39 search summary].
3. Wallet share / products per client, client retention.
4. Third-party product fees: ~25% of HDFC fees (Q4 FY26) [S1].

### b. Driver tree
- Revenue = AUM x yield; AUM growth = new families (referral, group cross-sell) x wallet share capture x market appreciation. RM capacity (families per RM) is the binding constraint.
AI-attachable: RM copilot (client brief, portfolio review prep, compliant proposal drafts), client reporting, service requests. Selling and trust remain human.

### c. Work profile / AI fit
- Low volume, high touch, English/Hindi (JUDGEMENT), suitability and mis-selling sensitivity high; data is rich but customers are few.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 3 | Large AUM, small share of bank revenue |
| Share AI can do/assist | 2 | RM prep and reporting only |
| Data/measurability | 3 | Good data, few clients; ROI hard to separate |
| Risk (5 = low) | 2 | Suitability/mis-selling exposure |
| Language/doc fit | 2 | Little vernacular; no high-volume voice |

---

## 7. Treasury

### a. Objective and KPIs
Objective: manage liquidity, ALM and investment portfolio; meet LCR/NSFR; earn trading/FX income within limits; transfer-price funds.
1. LCR/NSFR: HDFC LCR 113% (Sep'26; operating range 110-120%); Q4 FY26 average LCR 114%, NSFR 118% [S1][S2].
2. Net trading/MTM income and treasury yield: system treasury income ~0.4% of assets (annualised) in Q1 FY26 (CareEdge) [S41]; trading profit ~17% of non-interest income on average (RBI bulletin) [S42].
3. Cost of funds: HDFC ~4.4% (Q2 FY27, mgmt) and 4.4% in Q4 FY26 chart [S1][S2].
4. NIM: HDFC 3.38% (Q4 FY26), 3.32% (Q2 FY27) [S1][S2].
5. Investment portfolio MTM and market-risk limit use: not found.

### b. Driver tree
- NIM/treasury contribution = funding mix and cost (deposit vs wholesale) x asset yield x liquidity buffer cost x ALM mismatch positioning.
AI-attachable: forecasting deposit flows/liquidity, anomaly detection in dealing, trade surveillance, regulatory report drafting. Executive market views remain human. EY argues treasury trading gains are inherently fragile vs balance-sheet management [S43].

### c. Work profile / AI fit
- Tiny headcount and volume; quantitative models already established; English, market data; no customer interaction.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 3 | Meaningful but volatile; NIM mostly driven by market/policy |
| Share AI can do/assist | 2 | Forecasting/surveillance; judgement and mandates human |
| Data/measurability | 4 | Dense market data |
| Risk (5 = low) | 3 | No customer harm but financial/market loss risk |
| Language/doc fit | 1 | None |

---

## 8. Customer service / contact centre (shared)

### a. Objective and KPIs
Objective: resolve customer requests at low cost and high satisfaction; protect retention; stay inside RBI complaint-handling rules.
1. Cost per contact: not found.
2. First-contact resolution (FCR) / repeat-call rate: not found for HDFC.
3. IVR containment/self-service. SBI (older, ~2017-20): ~1.5 crore monthly calls, 40% self-served via IVR, rest by ~3,500 agents [S44]. Vendors claim traditional IVR containment of 18-32% vs 48-68% with voice AI (Tier C) [S45].
4. AHT, abandonment: vendor-only figures (Tier C) [S45]; HDFC: not found.
5. Complaints per million / ombudsman escalations. System: ORBIO complaints per lakh accounts 7.7 (FY25) vs 8.9 (FY24) [S46]; ORBIO complaints 3,67,855 in FY26 (+24.14%), disposal 96.36% [S32]; FY25 total 13.34 lakh (+13.55%); private banks' share 37.53% (first time above PSBs) [S30][S47]. HDFC-specific bank-wise count: not reliably found (a secondary report cites 4.42 lakh "other category" complaints for FY25 [S48] - unverified scope).
6. Contact-centre language mix: RBI's own helpline - Hindi >70% of 9.27 lakh calls in FY25 (regional languages ~22.8%, English ~6.7% per a secondary source I could not reopen) [S30]. This is a regulator line, not a bank; indicative only.
7. HDFC's EVA chatbot: >5 million queries from ~1 mn customers, >85% accuracy (bank page, undated) [S49].

### b. Driver tree
- Cost per resolved issue = (contacts per customer) x (cost per contact) / (FCR).
  - Contacts per customer: driven by product defects, billing confusion, dispute status checks (avoidable contacts) and proactive notifications.
  - Cost per contact = containment (share resolved without agent) + AHT for agent-handled calls + agent cost.
  - FCR = knowledge access, authentication speed, backend actions the bot can execute (not just answer).
- Complaints per million accounts = recurring contacts that were not resolved x escalation path.
AI-attachable drivers: voice-bot containment of routine intents (balance, card block, status), agent-assist summaries and next best action, call QA at 100% (versus sample), multilingual speech recognition. This is the clearest case of changing a driver (containment, AHT, repeat calls), not only "efficiency."

### c. Work profile / AI fit
- Volume: HDFC call volumes not found; SBI ~15 mn/month historically; scale for HDFC (100.6 mn customers) likely similar magnitude (JUDGEMENT).
- Nature: dominated by repetitive intents; long tail needs judgement/empathy.
- Language: Union Bank of India IVR offers 12 regional languages besides Hindi/English [S50] - regional language support is table stakes in PSBs; HDFC mix not found.
- Data: all calls recorded; outcomes measurable. Risk: wrong answer on fees/fraud causes complaints; RBI complaint metrics sensitive.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 4 | Large cost pool and retention/complaint exposure; smaller than loans' value |
| Share AI can do/assist | 5 | Majority of contacts are routine; 100% QA possible |
| Data/measurability | 5 | Every call is logged; metrics (containment, AHT, FCR) clear |
| Risk (5 = low) | 4 | Routine intents; guardrails and handoff manage errors |
| Language/doc fit | 5 | Voice-first and multilingual by nature |

Treat as a cross-cutting enabler (it serves every product) and also a standalone unit with its own P&L (cost per contact).

---

## 9. Collections & recoveries (shared)

### a. Objective and KPIs
Objective: keep delinquency from rolling into NPA at the lowest cost, within RBI recovery conduct rules.
1. Roll-forward (flow) rates by bucket (0-30 -> 31-60 -> 61-90 -> 90+): not found for HDFC or system. HDFC outcomes: Q4 FY26 slippages Rs 62 bn vs upgrades+recoveries Rs 46 bn and write-offs Rs 27 bn; GNPA 1.15%; credit cost 44 bps [S1][S2].
2. Cure rate / collection efficiency: not found.
3. Right-party contact, promise-to-pay (PTP) rate and PTP-kept rate: only vendor figures - e.g. one case claims PTP +28.4% to 5.65% on targeted portfolios; "10-25% PTP conversion improvement within 60-90 days" (Tier C) [S51][S52].
4. Cost per rupee collected: not found.
5. Recoveries from written-off loans: HDFC ~Rs 46-49 bn a year over the three years in the 20-F, ~90% retail (ordering of years unclear) [S4].
6. Complaints/conduct: recovery-related harassment complaints; RBI bars calls before 8 am and after 7 pm unless borrower consents [S53]; newer 2026 directions (call recording, agent lists, effective date reported as 1 Jul 2026 by one source and 1 Jan 2027 by another - unresolved) [S54].

### b. Driver tree
- Roll rate (bucket n -> n+1) = 1 - [contact rate x right-party contact (RPC) x PTP rate x PTP-kept rate] (+ self-cure without contact).
  - Contact rate = number/timing of attempts, dialler priority, channel (voice, WhatsApp, SMS), call windows 8am-7pm.
  - RPC = number hygiene, borrower's preferred time/language, caller identity trust.
  - PTP rate = conversation quality, hardship option offers, language match.
  - PTP-kept = reminder before due date, payment link, follow-up.
- Cost per rupee collected = (agent cost + field cost + legal) / collections; early-bucket voice AI shifts volume off expensive human agents and enables 100% attempt coverage; field and legal stay human for late buckets.
HDFC has publicly launched an "AI collections bot" helping customers stay "repayment ready" (Q2 FY27); no performance numbers disclosed [S2][S3]. The Q2 call does not attribute the 30% service TAT improvement to it [S2].

### c. Work profile / AI fit
- Volume: collection calls per month in Indian cards/retail portfolios: not found. Early-stage, high-volume, scripted contact is the natural target.
- Nature: structured, rule-bound; early-bucket reminders repetitive; late-bucket negotiation needs judgement and empathy.
- Language: borrowers in unsecured/vehicle/gold/MSME segments skew to Tier 2-6 and regional languages (JUDGEMENT); vendors claim 20-30% better commitment in local language (Tier C) [S52].
- Data: outcomes captured (PTP, payment). Risk: high customer-harm/conduct sensitivity; recording and consent rules.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 5 | Slippages/credit cost directly hit earnings; ~Rs 62 bn quarterly slippage |
| Share AI can do/assist | 4 | Early buckets, reminders, PTP capture, QA; field/legal human |
| Data/measurability | 5 | Contact -> PTP -> pay funnel is fully measurable |
| Risk (5 = low) | 2 | Harassment/conduct, recording and consent obligations |
| Language/doc fit | 5 | Pure voice, heavily multilingual |

Cross-cutting enabler that sits under cards, retail assets and CRB; best proof of driver-level change.

---

## 10. Operations - loan ops, account opening/KYC, trade finance (shared)

### a. Objective and KPIs
1. Turnaround time (TAT): HDFC product-delivery TAT -10-15%, service-delivery TAT -30% in Q2 FY27; straight-through processing "moving up significantly" [S2].
2. Cost per file / per account: not found.
3. First-time-right / rework: not found.
4. Straight-through-processing (STP) rate: not quantified.
5. Digital onboarding completion: vendor case - V-CIP drop-off ~70% before fix, completion 40% -> 80% after (Tier C) [S55]; V-CIP cost Rs 50-150 per customer (calculator, Tier C) [S56]; end-to-end digital savings-account abandonment: not found.
6. Headcount productivity: HDFC non-supervisory staff -8,153 in FY26 (CEO links to moving staff from back office to customer-facing roles) [S5][S6].

### b. Driver tree
- TAT = queue time + (number of rework loops x loop time) + system/verification time. Rework loops = 1 - FTR.
- Cost per file = touches per file x cost per touch.
AI-attachable drivers: document classification/extraction (including regional-language and handwritten), completeness check at intake (raising FTR), KYC match, trade-document discrepancy pre-checks (ICC notes liability stays with bank; AI as first-level, humans validate [S38]).

### c. Work profile / AI fit
- Highest document share of any unit; repetitive; rule-based; maker-checker controls available. Language: vernacular IDs/property papers. Risk: error propagates to credit or AML; mitigated by maker-checker.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 4 | Large headcount pool; HDFC already cut ~8,000 non-supervisory roles |
| Share AI can do/assist | 5 | Document-heavy and rule-based |
| Data/measurability | 4 | TAT and FTR measurable; cost per file not public |
| Risk (5 = low) | 3 | Errors compound; maker-checker contains |
| Language/doc fit | 4 | Mostly documents; vernacular papers help |

Cross-cutting enabler: its KPIs (TAT, FTR) belong to the retail assets and liabilities units' P&Ls.

---

## 11. Risk, fraud & compliance (shared)

### a. Objective and KPIs
1. Fraud losses and incidence: RBI system data FY26 - 10,114 fraud cases, Rs 48,021 crore (inflated by Rs 30,199 crore of legacy cases reclassified); card/internet/digital-payment frauds fell to 293 cases (Rs 29 crore) from 13,332 (Rs 517 crore) in FY25; private banks 3,956 cases, Rs 11,399 crore [S57]. HDFC-specific: not found.
2. False-positive ratio and alert-to-case conversion for AML/transaction monitoring: not found.
3. STR filing timeliness / regulatory findings: FIU-IND received 4.33 lakh STRs in FY22 (latest figures not retrieved) [S58].
4. Early-warning signal hit rate / NPA prevention: not found.
5. Compliance cost, audit findings: not found.

### b. Driver tree
- Fraud loss = attempts x (1 - detection rate) x loss per event; detection rate = model quality + real-time intervention + customer education.
- Compliance cost = alerts x review minutes per alert; false positives drive review volume.
AI-attachable: alert triage and narrative drafting, real-time fraud scoring, scam-call/voice-clone detection, KYC refresh. HDFC launched H-Security (digital fraud prevention), Kavach, Secure Lock [S2].

### c. Work profile / AI fit
- Volumes high (alerts), judgement and regulatory accountability high; language matters for scam-call content but not core.

### d. AI-fit score (JUDGEMENT)
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 4 | Fraud/regulatory penalty exposure large |
| Share AI can do/assist | 4 | Triage and detection; decisions human |
| Data/measurability | 4 | Labelled outcomes exist; public benchmarks do not |
| Risk (5 = low) | 2 | AI errors have regulatory consequences |
| Language/doc fit | 2 | Limited Indic voice/document dependence |

Better treated as a cross-cutting enabler/control layer than a standalone unit for a Sarvam story.

---

## 12. IT and HR (shared)

### a. Objective and KPIs
IT: availability, change cadence, cost as % of opex, developer productivity. HR: attrition, time-to-hire, cost per hire, training hours, productivity per employee.
- HDFC attrition 23.1% (FY26) vs 22.6% (FY25) and ~27% (FY24) [S6]; ~$1 bn technology investment over the last 5-6 years (mgmt) [S8]; staff costs 34% of Q4 FY26 opex (CALC) [S1]. Tech spend as % of opex: not found for HDFC (ICICI ~11% in FY26 [S8]).
- Internal GenAI: iCube HR chatbot, employee-productivity tools (annual report excerpts) [S9].

### b. Driver tree
- Attrition cost = attrition x (hiring + ramp-up) - the lever is onboarding speed and frontline-role churn (which drives repeated training; contact-centre and collections attrition is high, JUDGEMENT).
- Developer productivity = code assist and testing automation.

### c/d. AI fit (JUDGEMENT)
Internal-facing, low external customer risk, little Indic voice dependence.
| Criterion | Score | Reason |
|---|---|---|
| Value at stake | 2 | Cost pool real but not a P&L unit |
| Share AI can do/assist | 4 | Code, HR queries, recruitment screening |
| Data/measurability | 3 | Productivity hard to attribute |
| Risk (5 = low) | 4 | Internal; HR bias/privacy care needed |
| Language/doc fit | 2 | Minor |

Enabler, not a case-study unit.

---

## 13. Scorecard and ranking (JUDGEMENT)

Scores (1-5; risk is inverse so 5 = low risk). Weights: value 25%, AI share 25%, data 15%, risk 10%, language/doc fit 25% (chosen to reflect Sarvam's strengths; sensitivity below).

| # | Unit | Value | AI share | Data | Risk | Lang/doc | Weighted |
|---|---|---|---|---|---|---|---|
| 8 | Customer service / contact centre | 4 | 5 | 5 | 4 | 5 | 4.65 |
| 9 | Collections & recoveries | 5 | 4 | 5 | 2 | 5 | 4.45 |
| 2 | Retail assets | 5 | 4 | 4 | 3 | 5 | 4.40 |
| 3 | Payments & cards | 5 | 4 | 5 | 3 | 4 | 4.30 |
| 10 | Operations (loan ops/KYC/trade) | 4 | 5 | 4 | 3 | 4 | 4.15 |
| 1 | Branch banking / retail liabilities | 5 | 3 | 4 | 4 | 4 | 4.00 |
| 4 | Commercial & rural banking | 5 | 3 | 3 | 3 | 5 | 4.00 |
| 11 | Risk, fraud & compliance | 4 | 4 | 4 | 2 | 2 | 3.30 |
| 12 | IT & HR | 2 | 4 | 3 | 4 | 2 | 2.85 |
| 5 | Wholesale / corporate | 4 | 2 | 3 | 3 | 1 | 2.50 |
| 6 | Private banking & wealth | 3 | 2 | 3 | 2 | 2 | 2.40 |
| 7 | Treasury | 3 | 2 | 4 | 3 | 1 | 2.40 |

### Ranked shortlist: top 5 for the case study
1. Customer service / contact centre - highest AI fit: mostly routine voice contacts, every call measurable, multilingual by nature; KPIs (containment, AHT, FCR, repeat calls, complaints per million) are drivers AI changes directly. Caveat: HDFC's own call volumes and cost per contact were not found, and it is a shared function.
2. Collections & recoveries - the cleanest driver tree (contact -> right-party -> PTP -> kept -> roll rate) and direct P&L link (credit cost 44 bps; Rs 62 bn Q4 slippage); HDFC already launched an AI collections bot. Risk score is lowest here (conduct rules), so the case must show guardrails.
3. Retail assets (home, auto, two-wheeler, PL, gold) - 53% of AUM; document-heavy; TAT, first-time-right and conversion are AI-addressable; HDFC reports TAT gains already. Loan ops is folded in as the enabling engine.
4. Payments & cards - largest fee line (~32%), 26.3 mn cards, richest data; activation, revolve and early-delinquency drivers; complaint-heavy category.
5. Branch banking / retail liabilities - HDFC's core franchise (Rs 10.6 trn CASA, CASA ratio drifting down 38% -> 34%); AI changes activation, RM productivity and balance build. Scores equal to commercial & rural banking (4.00), chosen on size and relevance of CASA; commercial & rural banking is the first alternate and has the strongest Indic-language story (50% of branches semi-urban/rural, ~21% of AUM in small and mid-market). If Sarvam wants maximum language relevance, swap CRB in or fold rural voice onboarding into the branch unit.

Not in top 5: Operations (4.15) ranks above units 1 and 4 on score but is a shared enabler whose KPIs (TAT, FTR) are claimed by the lending and liabilities units, so it is treated as an enabler. Wholesale, wealth and treasury fit AI poorly on volume and language. Risk/fraud/compliance is a control layer with the highest regulatory sensitivity. IT/HR is internal.

Sensitivity: with equal weights, branch banking and CRB drop to ~4.0 vs contact centre 4.6 and cards/retail assets 4.2 - the ordering of the top 4 is stable; only the fifth slot (branch vs CRB) is a close call.

Cross-cutting enablers vs standalone: Customer service, collections and operations are shared utilities serving every product. For the case study, present them as horizontal AI capabilities with their own KPI sets, then show how they move each product unit's headline KPI (e.g. collections -> cards and retail-assets credit cost; operations -> retail assets TAT; service -> cards complaints). Risk/fraud/compliance and IT/HR are enablers only.

---

## 14. Data gaps (summary)
- HDFC contact-centre volumes, cost per contact, FCR, IVR containment, language mix: not found.
- Collections: bucket roll rates, cure rates, PTP/kept rates, calls per month, cost per rupee collected - no bank or independent data found; only vendor claims.
- Cards: HDFC activation rate, revolve rate, card-segment GNPA/slippages, calls per month: not found. Card PAR 90+ figures differ widely by definition (CIBIL ~2-2.4% vs JM Financial 8.9-15%).
- Home loans: documents per file, cost per file, FTR; HDFC TAT in days: not found.
- Branch: activation rate, cost per account, deposits per branch by centre type: not found (HDFC average per branch computed, not disclosed).
- CRB: HDFC MSME/agri-specific GNPA, TAT; SIDBI PDF could not be machine-read, numbers rely on search summaries.
- Wholesale/treasury/wealth: RM productivity, credit TAT, AUM per RM: not found.
- Compliance: FIU-IND recent STR counts and AML false-positive rates: not found.
- Per-bank RBI ombudsman complaint counts for HDFC: not reliably found.
- Several primary PDFs (CIBIL CMI Mar 2026, SIDBI Pulse, RBI annual reports) were blocked or not machine-readable; figures were taken from press summaries.

---

## Sources
[S1] HDFC Bank Q4 FY26 earnings presentation (text extracted from PDF): https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2025-2026/quarter-4/q4fy26-earnings-presentation.pdf
[S2] HDFC Bank Q2 FY27 earnings call transcript (17 Oct 2026): https://www.fool.com/earnings/call-transcripts/2026/10/18/hdfc-bank-hdb-q2-2027-earnings-call-transcript/ ; bank filing: https://nsearchives.nseindia.com/corporate/HDFCBANK_23102026224657_SEintimationTranscriptofearningscall17oct2026.pdf
[S3] Sovrenn Q2 FY27 concall summary: https://www.sovrenn.com/knowledge/hdfc-bank-concall-q2-fy27-results-18-8-deposit-growth-ai-integration-upward-margin-trajectory
[S4] HDFC Bank Form 20-F FY2026 (branches 9,689, 50.2% semi-urban/rural, 26.3 mn cards, 100.6 mn customers, recoveries on write-offs): https://www.sec.gov/Archives/edgar/data/0001144967/000119312526322004/d88195d20f.htm
[S5] HDFC workforce FY26 (Business Standard / Business Today): https://business-standard.com/industry/news/hdfc-bank-s-workforce-drops-by-over-3-300-amid-push-to-automate-operations-126071200343_1.html ; https://www.businesstoday.in/latest/corporate/story/hdfc-banks-automation-ai-push-cuts-over-3300-job-in-fy26-542523-2026-07-13
[S6] Attrition FY26: https://www.business-standard.com/industry/banking/private-bank-attrition-eases-in-fy26-amid-digitisation-led-workforce-cuts-126072401168_1.html
[S7] Q4 FY26 call (issuance share 21-22%): https://nsearchives.nseindia.com/corporate/HDFCBANK_24042026154113_SEintimationTranscriptofearningscall18April2026.pdf (fetch timed out; figure from search summary of https://finance.yahoo.com/markets/stocks/articles/hdfc-bank-q4-earnings-call-123427739.html)
[S8] Financial Express B2B (HDFC 5 use cases in production, 14 in development; pre-approved limits -50% effort; ICICI tech 11% of opex): https://www.financialexpressb2b.com/futech/features/from-22000-crore-in-ai-led-business-to-faster-loan-journeys-how-ai-is-paying-off-for-sbi-hdfc-bank-and-icici-bank-12392577
[S9] HDFC Integrated Annual Report 2025-26 (excerpts via search): https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf ; coverage https://www.businesstoday.in/latest/corporate/story/hdfc-bank-fy26-report-ai-ambitions-wealth-growth-esg-focus-rs60000-crore-fundraise-542380-2026-07-11
[S10] Crisil CASA decline (Business Standard): https://www.business-standard.com/amp/industry/news/crisil-warns-falling-casa-share-risks-bank-stability-125100301226_1.html
[S11] Inoperative Jan Dhan accounts / Findex: https://www.business-standard.com/finance/news/jan-dhan-inoperative-accounts-psbs-financial-inclusion-rupay-gap-125101500986_1.html
[S12] EY-CII rural/semi-urban survey (branch preference, secondary): https://www.business-standard.com/amp/economy/news/about-4-out-of-10-individuals-in-rural-semi-urban-india-prefer-upi-report-124121701029_1.html
[S13] EY, Customer experience reimagined (Indian banking): https://www.ey.com/content/dam/ey-unified-site/ey-com/en-in/insights/financial-services/documents/ey-customer-experience-reimagined-insights-for-the-indian-banking-sector.pdf
[S14] Metro share of incremental deposits: https://fintechbiznews.com/lenders-banks/66-of-incremental-deposits-contributed-by-metro-branches
[S15] RBI Report on Trend and Progress 2024-25 (mirror) and coverage: https://www.fidcindia.org.in/wp-content/uploads/2026/01/Report-on-Trend-and-Progress-of-Banking-in-India-2024-25.pdf ; https://www.freepressjournal.in/business/rbi-report-reveals-atm-dip-rural-banking-surge-in-fy25
[S16] Home-loan timeline (Kotak): https://www.kotak.bank.in/en/stories-in-focus/loans/home-loan/home-loan-processing-time.html (Tier C)
[S17] Home-loan disbursement guide: https://www.investkraft.com/blog/home-loan-disbursement-process (Tier C)
[S18] KPMG PSB digital transformation case: https://kpmg.com/in/en/services/advisory/consulting/business-consulting/connected-enterprise/case-study-digital-transformation-for-leading-public-sector-bank.html
[S19] RBI Financial Stability Report Dec 2025 (secondary summary): https://www.studyiq.com/articles/rbi-financial-stability-report/
[S20] CIBIL CMI (Sep 2024 figures via search) and Mar 2026 report (blocked): https://www.transunioncibil.com/content/dam/transunion-cibil/corporate/documents/cmi-digital-report-mar26.pdf
[S21] AffluenceQ aggregator of CIBIL data (unverified): https://creditq.affluenceq.com/
[S22] Gold loans growth and RBI LTV rules: https://www.kotakneo.com/news/sectors/gold-loans-lead-bank-nbfc-credit-growth-73-percent-rise-october-2026/
[S23] Gold loans share of retail credit growth: https://www.businesstoday.in/latest/economy/story/gold-loans-account-for-one-fourth-of-indias-retail-credit-growth-is-the-gold-crash-a-warning-for-lenders-571155-2026-12-04
[S24] Card market share: https://www.businesstoday.in/personal-finance/banking/story/who-dominates-indias-credit-card-market-hdfc-bank-leads-cards-sbi-card-tops-spending-539505-2026-06-27 ; https://www.businesstoday.in/personal-finance/banking/story/credit-card-spends-jump-to-rs219-lakh-crore-in-march-hdfc-hits-record-share-sbi-outperforms-527779-2026-04-28
[S25] Market cards in force: https://www.newkerala.com/news/a/indias-credit-card-base-expands-95-yoy-september-466.htm
[S26] Card activation column and RBI inactivity rule: https://business-standard.com/article/finance/why-not-credit-cards-for-nbfcs-a-tale-of-tears-behind-the-plastic-smile-122021400005_1.html (opinion, 2022)
[S27] Spend per card (Jefferies via Asianet; unverified): https://newsable.asianetnews.com/business/domestic-credit-cards-see-healthy-growth-amid-total-spending-slump-articleshow-qtq5rmf
[S28] Revolver share: https://www.whalesbook.com/news/English/bankingfinance/India-Credit-Card-Profits-Shrink-as-More-Customers-Pay-in-Full/6a0b7b51cfe07c0307ec1180
[S29] JM Financial card PAR 90+: https://aninews.in/news/business/credit-card-issuance-declines-in-q2fy26-amid-slowing-consumer-credit-growth-jm-financial20251223140001/
[S30] RBI Ombudsman FY25 (Tribune): https://www.tribuneindia.com/news/business/rbi-ombudsman-sees-13-34-lakh-complaints-in-fy25-loans-credit-cards-dominate ; RBI report: https://website.rbi.org.in/web/rbi/-/publications/annual-report-of-ombudsman-scheme-2024-25
[S31] Card complaints 50,811 (+20.04%): https://affairscloud.com/rbis-annual-report-of-ombudsman-scheme-2024-25-complaints-up-13-55-loans-and-credit-cards-lead-grievances/
[S32] RBI Ombudsman FY26 (3,67,855 complaints, 96.36% disposal): https://www.outlookmoney.com/banking/rbi-ombudsman-complaints-rise-24-per-cent-as-banks-face-more-loan-credit-card-digital-payment-grievances ; https://www.moneylife.in/article/digital-payment-failures-and-loan-closure-woes-drive-rbi-ombudsman-complaints-to-368-lakh/82351.html
[S33] SIDBI-CIBIL MSME Pulse July 2026: https://www.sidbi.in/head/uploads/msmepluse_documents/MSME_Pulse_Digital_Report_July_2026.pdf ; https://www.sidbi.in/blog/the-msme-credit-gap-in-india-what-does-the-data-say (figures from search summary)
[S34] RBIH digital KCC pilot: https://rbihub.in/?p=13161
[S35] SBI digital SME loans (GST-based): https://www.newkerala.com/news/o/sbi-processed-225-lakh-sme-digital-loans-august-2025-951
[S36] Gnani, multilingual banking (Tier C): https://www.gnani.ai/resources/blogs/the-rise-of-multilingual-banking-serving-indias-next-billion
[S37] EIU/Kotak corporate banking restructuring (RAROC): https://www.Kotak.com/content/dam/Kotak/files/pdf/restructuring-corporate-banking-in-india.pdf
[S38] ICC Banking Commission briefing on discrepancy rates: https://library.iccwbo.org//content//tfb//BRIEFINGS//20220627_TA_Briefing_No3_reducing_discrepancy_rates.pdf
[S39] HDFC private banking: https://v.hdfc.bank.in/wealth/about-us.html
[S40] Wealth & Society on HDFC wealth: https://www.wealthandsociety.com/updates-and-articles/can-hdfc-bank-turn-its-retail-banking-scale-into-a-wealth-management-advantage
[S41] CareEdge PPOP analysis Q1 FY26: https://www.careratings.com/uploads/newsfiles/1754047632_PPOP%20Analysis%20-%20Q1FY26.pdf
[S42] RBI bulletin on trading income: https://rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=22125
[S43] EY, bank treasury innovation: https://www.ey.com/en_in/insights/risk/how-banks-can-turn-treasury-into-a-competitive-advantage
[S44] SBI contact centre (older): http://finance.firm.in/sbi-revamps-call-centre-to-offer-30-banking-solutions-in-12-languages/
[S45] Voice-AI vendor claims on IVR containment (Tier C): https://caller.digital/blog/voice-ai-customer-service-india-2026 ; https://www.yuverse.ai/blog/voice-ai-replacing-ivr-systems-indian-banks
[S46] RBI Ombudsman per-lakh-accounts figure (via coverage): https://rbi.org.in/scripts/PublicationsView.aspx?id=23441
[S47] Private banks overtake PSBs in complaints: https://www.moneylife.in/article/194-lakh-banking-ombudsman-complaints-044-percentage-compensation-payout-complaints-against-private-banks-surge-past-psbs/79029.html
[S48] Bank-wise complaint counts (unreliable): https://www.goodreturns.in/news/rbi-ombudsman-report-fy25-sbi-faces-maximum-customer-grievances-axis-bank-highest-among-private-pl-011-1450243.html
[S49] HDFC EVA: https://www.hdfc.bank.in/ways-to-bank/digital-banking/eva-chatbot
[S50] Union Bank IVR languages: https://www.unionbankofindia.bank.in/en/common/contact-us
[S51] Gnani BFSI voice AI case figures (Tier C): https://www.gnani.ai/industries/banking-and-lending
[S52] Voice-AI collections claims (Tier C): https://www.voiceindia.ai/resources/faq ; https://caller.digital/blog/voice-ai-emi-collections-india-playbook
[S53] RBI recovery agents (calling hours): https://website.rbi.org.in/web/rbi/-/notifications/outsourcing-of-financial-services-responsibilities-of-regulated-entities-employing-recovery-agents-12378
[S54] 2026 recovery rules (effective date conflict): https://www.zeebiz.com/personal-finance/banking/news-rbi-tightens-loan-recovery-rules-no-calls-after-7-pm-banks-must-list-recovery-agents-from-july-2026-390383 ; https://exotel.com/rbi-loan-recovery-guidelines
[S55] Video KYC drop-off case (Tier C): https://www.cashfree.com/case-study/leading-private-bank-cuts-video-kyc-drop-offs-by-50-with-unified-onboarding/
[S56] KYC cost calculator (Tier C): https://upgrowth.in/calculator/kyc-cost-calculator/
[S57] RBI fraud data FY26: https://www.business-standard.com/industry/banking/bank-fraud-cases-halve-but-value-climbs-to-48-000-crore-rbi-data-126052900631_1.html
[S58] FIU-IND annual report FY2021-22: https://fiuindia.gov.in/pdfs/downloads/AnnualReport2021_22.pdf
[S59] EY GenAI productivity in Indian banking operations (projection up to 46% by 2030): https://www.ey.com/en_in/newsroom/2025/03/gen-ai-to-drive-productivity-gains-of-up-to-46-percent-in-indian-banking-ops-by-2030
