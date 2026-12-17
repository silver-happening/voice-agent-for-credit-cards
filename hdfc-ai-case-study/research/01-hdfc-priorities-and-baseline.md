# HDFC Bank: FY27 priorities, business units and baseline numbers

Research thread 1 of the "What AI can deliver for HDFC Bank" case study (Sarvam AI business team).
As-of date: 13 December 2026. FY27 = Apr 2026 to Mar 2027. Q3 FY27 (Oct to Dec 2026) results are NOT yet out (expected Jan 2027), so the latest hard numbers are Q2 FY27 (quarter to 30 Sep 2026) and FY26.

Labelling: **DISCLOSED** = from the bank (earnings deck, call transcript filed on the exchanges, annual report, 20-F). **REPORTED** = press or analyst. **DERIVED** = my arithmetic on disclosed figures (shown with the formula). Nothing is estimated; gaps are listed in section 6. Source codes [S1] etc. map to the list at the end. Units: 1 lakh crore = 1 trillion (tn) rupees = 1,000 bn. Standalone Indian GAAP unless stated.

---

## 0. Corrections and confirmations to the first-pass notes

| First-pass claim | Verdict | Detail |
|---|---|---|
| Q2 deposits +18.8% YoY, ~4 pts from FCNR(B) swap window | CONFIRMED (DISCLOSED) | Period-end deposits Rs 33,274 bn; call says "including a 4 percentage point lift" from the window [S1 p5, S2 p2] |
| CASA +10.8% | CONFIRMED | CASA Rs 10,519 bn (CA 3,356 + SA 7,163); retail CASA +11.2% YoY per CEO [S1 p9, S2] |
| Retail disbursements >Rs 90,000 cr vs Rs 76,000 cr in Q1 | CONFIRMED | [S2 p2] |
| Total AUM +15.3% | CONFIRMED, with caveat | Includes a 1.9% impact of FCNR(B) leverage loans (Rs 548 bn) [S2 p2, S1 p10] |
| 1.7M liability relationships in the quarter | CONFIRMED | "25% higher than Q1", 33% above Q4 FY26 [S2] |
| Branch-sourced deposits ~80% | CONFIRMED | Average retail-branch share 80%, wholesale 20% (was 17-18% a year ago) [S1 p9] |
| "CD ratio back to 85-90% in FY27" | NOT STILL OPERATIVE | In April 2026 the CEO said "The loan deposit ratio is not a constraint", citing RBI's focus on LCR/NSFR [S4 p3]. The metric to watch is now LCR. DERIVED CD ratio is ~96% at Sep'26 (section 2). |
| Neev; 5 use cases in production, 14 in development | CONFIRMED, but source is the Q4 FY26 call (18 Apr 2026), not the annual-report text | [S4 p4]. The 20-F calls them "five governed Lighthouse programs" [S6] |
| Headcount down 3,343 to 2,11,178 | CONFIRMED | 214,521 (Mar'25) to 211,178 (Mar'26) [S6]; 2,10,109 at Sep'26 [S1 p38] |
| 234 branches added in FY26; advances +12.1%; deposits +14.4% | CONFIRMED | [S5 MD letter pp13-16] |
| SmartWealth ~8.5 lakh clients | CONFIRMED | "over 8.5 lakh clients, covering 86,500 households with Rs 6.36 lakh crore AUM" (as printed) [S5 ESG section] |
| Rs 60,000 cr bond raise | CORRECTED | This is a shareholder enabling resolution (31st AGM, 8 Aug 2025) allowing borrowing "not exceeding Rs 60,000 crore" via long-term, AT1 and Tier II bonds [S5 secretarial audit]. I found no disclosure that Rs 60,000 cr was actually raised. |
| Anup Bagchi succeeding Jagdishan | CONFIRMED | Took charge 27 Oct 2026 (REPORTED, [P1][P2]); attended the 17 Oct Q2 call as Additional Director [S2] |
| Chairman resignation / governance questions | CONFIRMED and more detailed | Atanu Chakraborty (part-time Chairman) resigned 18 Mar 2026; Keki Mistry interim chair from 19 Mar; external legal review (reported 26 Jun 2026) found his claims "not substantiated"; Rajiv Kumar appointed chair (board decision 29 Jun 2026) [S5, S3]. Separate MSRDC deposit matter led to Rs 1 lakh penalties on CEO, CFO and Retail Assets head in July 2026 (REPORTED, section 5). |

New facts not in the first pass: Deputy MD Kaizad Bharucha leaves 31 Dec 2026; CFO Srinivasan Vaidyanathan retired 30 Nov 2026, Puneet Sharma CFO from 1 Dec 2026; group head Rakesh Singh resigning effective 28 Feb 2027 (section 3.3).

---

## 1. Bank-level FY27 priorities as management has stated them

### 1.1 What management says it is optimising (the "frame")

DISCLOSED. CEO/CFO language, April to October 2026:

- **Returns over margin.** CFO on Q4 FY26 call: "ROA is what we should focus on" [S4 p9]. CEO: "The guiding principle is return on assets, loan growth and deposit growth, and quality of the balance sheet", culminating in "consistent EPS growth" [S4 p4].
- **Turnaround time and service as the lever.** Q1 FY27 CEO: focus is "customer focus, to the level of obsession", "embedding AI in our journeys", cutting turnaround time, and releasing back-end capacity to "the customer-facing end" [S3 pp9-10]. Q1 opening: "trying to take customer service to a different level" on turnaround time [S3 p2].
- **Harvest the investment cycle.** Q4 CEO: investments over 5 to 6 years (branches nearly doubled to ~9,700; customers ~100 mn; tech spend "more than quadrupled to around $1 billion") "is going to provide a huge operating leverage in the future" [S4 p2]. Q1: "we are probably at the cusp of harnessing these investments" with returns "over the next two to three years" [S3 p15].
- **Rebuild low-cost liabilities.** Q1 CEO: aim to "reach to somewhere near the pre-merger levels" of CASA (~38%, vs 40% before the merger) [S3 p8]. Q2: Anup Bagchi's strategy to reduce reliance on corporate liabilities is due "in probably a month's time or so" [S2 p6, p14].
- **Retail and MSME mix up.** CFO Q1: retail mix is 52% against an aspiration near ~60% "because that's where we will mirror the economic growth" [S3 p7].
- **Governance reset.** New part-time chairman (Rajiv Kumar, appointed June 2026) signalled as "stability" [S3 p2]; board seeking another executive director [S3 p4].

### 1.2 Priorities by source

| Source | What management named as priorities | Status |
|---|---|---|
| **Q4 FY26 call, 18 Apr 2026** [S4] | (a) Keep growth momentum (12% loan growth in FY26 vs 5.4% FY25; system estimate 10.5-11.5% earlier; no numeric FY27 target given, geopolitics flagged). (b) Granular deposits: "less than 3 crores" retail time deposits rose from 31% to 47% of net deposit accretion. (c) Tech as moat: in-house AI platform with "5 use cases in production and 14 more in development". (d) Operating leverage: cost growth ~6.5-7% in FY26 vs faster top line; cost-to-assets ~1.9%, "best-in-class" with more room from technology. (e) Retail growth levers: mortgages distribution 6,800 to ~7,800+ locations, 10-second loans, salary-account base, gold loans, SME (business banking growing ~20%, expected "18% to 20%, 21%"). | DISCLOSED |
| **Q1 FY27 call, 18 Jul 2026** [S3] | (a) "Pressing the pedal" on advances. (b) FCNR(B) swap window mobilisation (no number given). (c) ECLGS 5.0 for mid-market (Rs 14,000 cr disbursed by 30 Jun). (d) Customer service and turnaround time measured "at a more granular level". (e) GenAI: "on the cusp of harnessing some of the GenAI technologies"; "lighthouse programs that will go into production during the course of the year"; using AI to "augment our defence mechanisms". (f) "Stepping up the multiple product offerings and one customer view". (g) Account-acquisition guardrails (mule accounts) now done, so "ready to press the pedal" on acquisition for "the next nine months". (h) Distribution investment "slightly muted", tech investment continuing. | DISCLOSED |
| **Q2 FY27 call, 17 Oct 2026** [S2] | (a) Daily operating rigor from May 2026: same-day resolution of products, services, queries, complaints. (b) AI "into the heart of how the bank operates": edge security, AI conversational banking, AI collections bot. (c) Retail asset growth (ex-agri) 11.2% YoY; MSME and mid-market 23.5%. (d) Margin at "the bottom", upward from Q3. (e) LCR glide path and "structural adjustments" to liabilities to come from incoming CEO. (f) Workforce: flat to rising only "over maybe three, four years' time", mix shift to frontline. (g) Prepare for draft bancassurance commission cuts. | DISCLOSED |
| **FY26 annual report, released ~10 Jul 2026** [S5] | Chairman (Keki Mistry): "AI with guardrails", "Neev" as the "unified, in-house foundation", governance and cybersecurity. MD letter (Jagdishan): "leverage technology, particularly AI, for an enhanced customer experience"; "Cyber frauds and dispute resolution are the two main areas of concern"; "accelerating our investments in AI"; branches "central" in deeper geographies; redeploy talent "from backend functions ... to customer-facing roles". | DISCLOSED |
| **AGM, 5 Aug 2026 (32nd, video conference)** | Jagdishan reportedly outlined a three-year technology-led plan; housing finance and MSME as the two expansion areas; governance questions on the MSRDC deposit matter. The NSE AGM outcome filing (HDFCBANK_05082026205958_AGM_outcome_cover_letter_2026.pdf) lists a summary but could not be fetched (timeout). No verbatim transcript found. | REPORTED [P6] |
| **Investor call, 19 Mar 2026** [S7] | Governance reassurance after the chairman's resignation; chairman Keki Mistry: "no material matters at this point of time". Not a strategy event. | DISCLOSED |
| **Incoming CEO, Anup Bagchi** [S2 p5-6] | On his first call: near-term he will "engage with regulators, customers, shareholders and other stakeholders"; will focus on "AI technology and digital infrastructures" opportunities "with prudence and discipline"; and "will soon present a perspective on growth, margins, quality and productivity". Outgoing CEO said Bagchi would unveil strategy to analysts and the sell-side "in probably a month's time". **I found no published Bagchi strategy document, analyst meet or interview between 27 Oct and 13 Dec 2026.** | DISCLOSED (call); strategy: NOT FOUND |
| Press "six priorities" for Bagchi (deposits, profitability, technology, trust, talent, customer experience) and a "30% cost-to-income target" | These appear in an IBTimes India opinion piece (6 Oct 2026) with no primary source and no Bagchi quotes. The 30% figure conflicts with the bank's reported core cost-to-income of 39.1% (Q2 FY27). **Treat as unverified; do not use.** | REPORTED, UNVERIFIED [P7] |
| Investor day / analyst meet | No separate FY27 investor day found. The 19 Mar 2026 call and the quarterly calls are the only investor events I could locate on the IR site. | NOT FOUND |

### 1.3 Guidance table

| Metric | What management said | Date / source | Status |
|---|---|---|---|
| Loan growth vs system | Earlier stance of "above system" not repeated. CEO: "we would like to sort of just leave it at that to say that our trajectory is in the right direction". CFO and CEO say judge over a full year, not quarter. No numeric FY27 guide. EOP loan growth 16.3% YoY gross advances / 15.3% AUM at Sep'26 (system comparator not disclosed on call). | [S4 p7-8], [S3 p2], [S1] | DISCLOSED |
| Segment growth hints | Business banking "18% to 20%, 21%"; wholesale grew ~18% in Q1; mortgage disbursements ~+14% YoY, wheels and unsecured disbursement growth ~20% (Q1). | [S4 p12], [S3 pp12-13] | DISCLOSED |
| Deposit growth | Aim to keep growing faster than system and gain share; "we continue to gain market share both on an incremental basis and on a stock basis" (Q1). Deposit share 11.5% of system at Sep'26 vs 8.3% Sep'20. No numeric guide. | [S3 p2], [S1 p40] | DISCLOSED |
| CD ratio path | Guidance of 85-90% by FY27 (from 2025) was superseded: "no longer a binding constraint" (Apr 2026). Actual DERIVED ~96% (Sep'26). | [S4 p3] | DISCLOSED / DERIVED |
| CASA ratio | Vision is "somewhere near the pre-merger levels or just around the time of the merger, which was around 38"; now 32%. "A journey and not a shorter-term impact"; "over the next two, three years". Retail CASA ratio (excl. wholesale) is in "the late 40s". | [S3 p8], [S2 p13] | DISCLOSED |
| NIM | Q2 FY27 3.32% (IEA) / 3.16% (total assets) is "at the bottom"; "The trajectory will be upward from the next quarter onwards"; ~70% of loans floating, repo hike of 25 bps in Oct 2026 "should largely be factored in by December"; full-quarter FCNR(B) cost is an offset; net "neutral to positive". Structural lever: borrowings 11% of liabilities vs industry 5-6%; cost-of-funds opportunity of 40-50 bps "not going to change in a hurry". | [S2 pp9-10], [S3 pp4,7] | DISCLOSED |
| Cost-to-income / opex | No target. FY26 reported cost-to-income 38.0%, core 39.5% (down from 40.5%); Q2 FY27 core 39.1%. Opex growth ~6.5-7% in FY26. "operating leverage kicking in and enhancing your ROAs" from tech. | [S5], [S4 p10], [S1 p17] | DISCLOSED |
| ROA | "Stable at 1.9 per cent" in FY26 (1.94%); Q2 FY27 1.78%. Longer-term "profit growth should be at or above the balance sheet growth". No explicit ROA target. | [S5], [S1], [S3 p10] | DISCLOSED |
| Credit cost | 44 bps Q2 FY27. No forward guidance. "Credit environment has also been benign for a long time". ECL regime starts 1 Apr 2027: CFO says transition adequately provisioned, ongoing impact "nothing material, but there will be some" (floors: 1% unsecured stage 1, 5% stage 2). | [S2 p11], [S3 pp11-12] | DISCLOSED |
| LCR glide path | Operate "between 110 and 120", ideally around 115; LCR at 113% acts as "an important kind of a floor" for loan growth; "a glide path" to be shared by new CEO "in the near future". NSFR 118% (Sep'26). | [S2 pp15-16], [S1 p6] | DISCLOSED |
| Workforce | "It will remain flat and probably it will start to increase over maybe three, four years' time"; "Anup says that he is also on the same page". Mix to shift to frontline; fewer back-end. | [S2 pp14-15] | DISCLOSED |
| Insurance fee income | Draft IRDAI bancassurance norms: commission cut "pretty high impact" in current form; comments due Nov 2026. | [S2 pp16-17] | DISCLOSED |
| PSL | Aggregate ~50% achieved; shortfall in small and marginal farmer sub-target, buying in market at high cost. | [S2 p17] | DISCLOSED |

---

## 2. Baseline numbers (latest available)

Sources: [S1] Q2 FY27 earnings deck unless stated; FY26 from [S5] annual report / [S6] 20-F.

### 2.1 Balance sheet, deposits and funding

| Item | Value | Date | Source | Status |
|---|---|---|---|---|
| Total assets | Rs 45,778 bn | Sep'26 | S1 p5 | DISCLOSED |
| Total deposits (EOP) | Rs 33,274 bn, +18.8% YoY, +4.9% QoQ (Mar'26: Rs 31,053 bn) | Sep'26 | S1 pp5,7 | DISCLOSED |
| Average deposits | Rs 31,664 bn, +16.8% YoY | Q2 FY27 | S1 p3 | DISCLOSED |
| CASA (CA + SA) | Rs 10,519 bn (CA 3,356; SA 7,163), +10.8% YoY, +2.6% QoQ | Sep'26 | S1 p9 | DISCLOSED |
| CASA ratio | 32% (reported); 31.6% by arithmetic (10,519/33,274). Peak 34% through Mar'26. Cf. 38% Sep'23, 38% Mar'24, 35% Mar'25 | Sep'26 | S1 pp9,15 | DISCLOSED / DERIVED |
| Time deposits | +22.8% YoY (+Rs 4.23 tn), +6.1% QoQ; ~Rs 22,755 bn by subtraction | Sep'26 | S1 p9 | DISCLOSED / DERIVED |
| Retail-branch vs wholesale (avg deposits) | 80% / 20% (Q1 FY26: 82/18; Q2 FY26: 83/17). CFO: branch-driven "about 80% or so" | Q2 FY27 | S1 p9, S2 p16 | DISCLOSED |
| Retail CASA ratio | "late 40s" (CEO, "not in the public domain as yet") | Oct'26 | S2 p13 | DISCLOSED (verbal) |
| Share of customers with a time deposit | 14% | Jul'26 | S3 p10 | DISCLOSED |
| Borrowings | Rs 4,890 bn; 11% of total liabilities (Mar'24: 18%; Sep'23: 21%). Industry norm cited 5-6% | Sep'26 | S1 pp5,15; S3 p7 | DISCLOSED |
| Cost of funds | 4.4% (flat QoQ; was 4.8% Sep'23) | Q2 FY27 | S1 p15 | DISCLOSED |
| LCR (average) / NSFR | 113% / 118% | Sep'26 | S1 p6 | DISCLOSED |
| Capital adequacy / CET1 | 18.9% / 17.1% | Sep'26 | S1 p3 | DISCLOSED |
| Deposit market share | 11.5% of system (8.3% in Sep'20) | Sep'26 | S1 p40 | DISCLOSED |
| CASA market share | 10.2% (8.3% in Sep'20), as of Jun'26 RBI data | Jun'26 | S1 p40 | DISCLOSED |
| Special FCNR(B) swap window | ~4 pts of the 18.8% deposit growth; RBI window inflows ~$133 bn system-wide (CEO) | Q2 FY27 | S2 p2 | DISCLOSED |
| Incremental retail deposits share | "<Rs 3 crore" retail deposits = 47% of FY26 net accretion (31% in FY25) | FY26 | S4 p4 | DISCLOSED |
| Deposits per average branch | Rs 3.46 bn (Rs 2.33 bn in Sep'20); CFO in July: "INR330 crores per branch" | Sep'26 | S1 p38, S3 p5 | DISCLOSED |

### 2.2 Advances and mix

| Segment (Rs bn) | Sep'25 | Jun'26 | Sep'26 | YoY | Source |
|---|---|---|---|---|---|
| Retail (total) | 15,554 | 16,315 | 17,378 | 11.7% | S1 p10 |
| of which Mortgage | 8,565 | 9,005 | 9,205 | 7.5% | S1 p10 |
| of which Retail Assets (PL, cards/payments, auto/2W, agri, other) | 6,989 | 7,310 | 8,173 | 16.9% (9.1% excl. FCNR leverage loans of Rs 548 bn) | S1 p10 |
| Small and mid-market (CRB) | 5,718 | 6,556 | 7,061 | 23.5% | S1 p10 |
| of which Business Banking | 4,107 | 4,823 | 5,259 | 28.1% | S1 p10 |
| of which Commercial Transportation | 1,612 | 1,733 | 1,802 | 11.8% | S1 p10 |
| Corporate and other wholesale | 7,416 | 8,401 | 8,635 | 16.4% | S1 p10 |
| Advances under management (AUM) | 28,688 | 31,272 | 33,074 | 15.3% | S1 p10 |
| Gross advances (after IBPC/securitisation) | 27,692 | 30,608 | 32,195 | 16.3% | S1 p10 |
| Net advances | 27,464 | 30,373 | 31,956 | 16.4% | S1 p5 |

- AUM mix at Sep'26: Retail 53% (mortgage 28%, retail assets 25%), small/mid-market 21% (business banking 16%, CV 5%), corporate and other wholesale 26% [S1 p15]. DISCLOSED.
- Composition of Retail Assets (Rs 8,173 bn) at Sep'26: Personal loans 28%, Auto/2W 22%, Payments (incl. cards) 15%, Agri 16%, Other retail 19% [S1 p10, read from the chart]. DISCLOSED.
- **CD ratio: not disclosed in the Q2 deck. DERIVED:** net advances/deposits = 31,956/33,274 = **96.0%** (Sep'26); gross advances/deposits = 96.8%; Sep'25 = 98.0% (net); Mar'26 = 2,937,166/3,105,250 = 94.6% (gross, annual-report figures). Treat as my arithmetic, not a bank-reported ratio.
- FY26 year-end: advances Rs 29.37 lakh crore (+12.1%), deposits Rs 31.05 lakh crore (+14.4%) [S5 p5].
- 20-F (US GAAP-style classification, different from the deck): retail loans Rs 23,581 bn = 74.7% of gross loans at 31 Mar 2026, of which 18.5% unsecured [S6]. Personal loans/credit cards Rs 3,625.8 bn (15.4% of retail loans); housing loans Rs 7,465.0 bn (31.7%); retail business banking Rs 5,937.1 bn (25.2%); auto Rs 1,685.7 bn (7.1%); CV/CE finance Rs 2,054.8 bn (8.7%) [S6]. DISCLOSED.
- **Unsecured (cards + PL) book:** Rs 3,625.8 bn at Mar'26 (20-F). Sep'26 not separately disclosed. Indicative only: PL 28% + Payments 15% of Rs 8,173 bn retail assets = ~Rs 3,500 bn (DERIVED; "Payments" may include non-card items). Cards book grew only ~2.3% YoY in Q1 FY27 while spends grew ~13%; personal loans still "single digit" growth [S3 p14].
- Mortgage book inherited from HDFC Ltd at 1 Jul 2023: Rs 5,241.9 bn [S6]. Mortgage book Sep'26 Rs 9,205 bn (S1).

### 2.3 Profitability, efficiency, asset quality

| Item | Q2 FY27 | FY26 | Source |
|---|---|---|---|
| Net interest income | Rs 346.2 bn (+9.7% YoY) | n/a in my extract (FY26 net revenue Rs 1,91,218.6 cr) | S1 p4, S5 |
| Non-interest income | Rs 138.3 bn (-3.6% YoY) | Other income Rs 62,533 cr | S1 p4, S5 |
| Net revenue | Rs 484.5 bn (+5.6%) | Rs 1,91,218.6 cr | S1, S5 |
| Operating expenses | Rs 189.7 bn (+5.5% YoY); staff ~Rs 68 bn, other ~Rs 122 bn (read from chart) | Rs 72,660 cr (726.6 bn) | S1 pp4,17; S5 P&L |
| Employee cost | ~Rs 68 bn in Q2 (chart) | Rs 26,050 cr (Rs 23,901 cr in FY25); ~36% of opex (DERIVED 260.5/726.6) | S5 Sch. 16 |
| Provisions | Rs 35.7 bn | n/a | S1 p4 |
| PAT standalone | Rs 195.1 bn (+4.7% YoY; ~+12.6% ex treasury trading gains) | Rs 74,671 cr (+10.9%) | S1 pp2,4; S5 |
| PAT consolidated | Rs 207.0 bn (+5.6%) | n/a | S1 p28 |
| NIM | 3.32% on IEA; 3.16% on total assets | 3.34% on average assets | S1 p3; S5 MD letter |
| Cost-to-income | Core 39.1% | 38.0% reported; 39.5% core (CFO) | S1 p17; S5; S4 |
| Cost-to-assets | ~1.7% | ~1.9% | S1 p17 |
| ROA / ROE | 1.78% / 13.5% | 1.94% / 14.3% | S1; S5 |
| GNPA / NNPA | 1.11% (ex-agri 0.87%) / ~0.4% | 1.15% / 0.38% | S1 pp2,18; S5 |
| Credit cost | 44 bps | n/a | S1 p20 |
| Stock of provisions | Rs 735 bn; specific PCR 67% | n/a | S1 p20 |
| Tech cost as % of opex | ~11% in FY26 (vs ~6% in FY21); DERIVED ~Rs 8,000 cr (11% of Rs 72,660 cr) | | S1 p44 |
| Tech investments | "more than quadrupled to around $1 billion" over 5-6 years (CEO) | | S4 p2 |
| Subsidiaries (Sep'26) | HDB Financial (74.1% stake; 24.8 mn customers; loan book Rs 1,245 bn); HDFC Life (50.5%); HDFC AMC (52.3%; 17.7 mn investors); HDFC ERGO (50.2%); HDFC Securities (93.9%; 8.3 mn customers) | | S1 pp22-27 |

Note on Q2 FY27 press numbers: some aggregator pages cite profit of Rs 18,610 cr or Rs 20,700 cr; the deck says standalone Rs 195.1 bn (Rs 19,510 cr) and consolidated Rs 207.0 bn. Use the deck.

### 2.4 Distribution, customers, people

| Item | Value | Date | Source | Status |
|---|---|---|---|---|
| Branches | 9,706 (+161 YoY; +12 QoQ). Mix: Metro 29%, Urban 21%, Semi-urban 33%, Rural 17% (semi-urban + rural = 50%; 20-F: 50.2% at Mar'26) | Sep'26 | S1 p12, p38; S6 | DISCLOSED |
| Branch vintage | 0-3 yrs 19%; 3-5 yrs 23%; 5-10 yrs 12%; 10-15 yrs 24%; 15+ yrs 22% (~40% under 5 years) | Sep'26 | S1 p12; S3 p5 | DISCLOSED |
| Branches added FY26 | 234 (total 9,689 incl. 5 overseas and 9 DBUs) | Mar'26 | S5 p17 | DISCLOSED |
| ATMs + cash recyclers | 21,172; business correspondents 14,400; 4,175 cities/towns; 2.52 lakh+ villages | Mar'26 | S5 p7, S6 | DISCLOSED (Sep'26 NOT FOUND) |
| Customers | 103.6 mn (Sep'26, Kantar slide); 101 mn (Mar'26, BRSR); 100.6 mn (20-F) | | S1 p39; S5; S6 | DISCLOSED |
| Customer acquisition | 6-8 mn customers a year (CEO, Apr'26); 1.7 mn liability relationships in Q2 FY27; 22% of customers under 30, 42% under 40 | | S4 p2; S2 | DISCLOSED |
| Employees | 2,11,178 (Mar'26; -3,343 YoY); 2,10,109 (Sep'26). Women 26.6% | | S5 p4; S1 p38 | DISCLOSED |
| Attrition | 23.1% in FY26 (22.6% FY25; 26.9% FY24; 34.2% FY23); 49,214 employee exits in FY26 | FY26 | S5 pp4,177-179 | DISCLOSED |
| Learning hours | 1.36 crore hours in FY26 | FY26 | S5 | DISCLOSED |

### 2.5 Cards and payments

| Item | Value | Source | Status |
|---|---|---|---|
| Credit cards outstanding | 26.3 mn (Mar'26) vs 23.8 mn (Mar'25) (+10.5%). 20-F: "largest credit card issuer in India" | S6 | DISCLOSED |
| Credit card customers | "portfolio exceeding two crore customers" | S5 Payments section | DISCLOSED |
| New card issuance | FY26: credit cards issued +11% YoY vs industry ~7%. Q2 FY27: 1.4 mn new cards, ~19% QoQ. ">50 lakh new cards annually over the last three years" | S5; S2 p4 | DISCLOSED |
| Market share (CEO, Apr'26) | Issuance 21-22% of system; card spends 26-28%; merchant acquiring 35-36% | S4 p3 | DISCLOSED (verbal) |
| Card spends | FY26 +18% YoY vs industry ~10%. Q1 FY27 spends ~+13% while book grew ~2.3% | S5; S3 p14 | DISCLOSED |
| Cards in force share (RBI-based) / spends in Rs | NOT FOUND | | |
| Total cards issued FY26 (credit + debit + prepaid) | "over nine crore" | S5 | DISCLOSED |
| MyCards (card servicing platform) | 4.5 crore registered customers | S5 | DISCLOSED |
| PayZapp | ~2.08 crore registered users; 50 lakh+ monthly active | S5 | DISCLOSED |
| Acceptance points | 59 lakh+ | S5 | DISCLOSED |
| Credit card complaints | 1,43,894 received in FY26 (+24% YoY); see 2.7 | S5 Annex 6 | DISCLOSED |

### 2.6 HDFC Ltd legacy and cross-sell

| Item | Value | Source | Status |
|---|---|---|---|
| Share of inherited HDFC Ltd home-loan customers with liabilities at the bank | 36% at merger to "as high as 50%" within ~2.5 years | S4 p12-13 | DISCLOSED (verbal) |
| New home loans where customer opens a liability account | 98% (CFO/DMD, Apr'26); annual report: SA opened for "over 95 per cent of the new to bank home loan customers" by disbursement | S4; S5 | DISCLOSED |
| Home-loan customers paying EMI from own account | ~60-65% of the 50% stock | S4 p13 | DISCLOSED |
| CASA from home-loan customers | Rs 50,000 cr at merger to Rs 86,000 cr (Apr'26) | S4 p13 | DISCLOSED |
| Average balances of home-loan customers with liabilities | 2x to 2.25x standard | S4 p13 | DISCLOSED |
| Home-loan customers with an active credit card (stock) | ~23% | S4 p13 | DISCLOSED |
| Credit Protect Life attach rate (FY26 home-loan customers) | 35%; property insurance attach 26% | S5 MD letter | DISCLOSED |
| Mortgage reach | Locations increased from ~6,800 to 7,800+ (close to 8,000) | S4 p11 | DISCLOSED |
| Number of legacy HDFC Ltd customers | NOT FOUND | | |

### 2.7 Digital adoption, contact-centre and AI volumes, complaints

| Item | Value | Source | Status |
|---|---|---|---|
| Digital adoption | 98% of financial transactions digital (AR); 97% of payments and service transactions and 92% of acquisition journeys digital (CEO, Apr'26) | S5 p5; S4 p4 | DISCLOSED |
| Mobile app | 60 mn+ registered customers (CEO, Apr'26) | S4 p3 | DISCLOSED |
| Unassisted digital channels' share of business | 20% to 60% across cards, PL, savings, lending journeys | S5 digital marketing | DISCLOSED |
| Website visits FY26 | 132.64 crore | S5 | DISCLOSED |
| WhatsApp ChatBanking | >1 crore unique monthly active users | S5 timeline | DISCLOSED |
| Virtual channel (Virtual Relationship + Virtual Care) | ~23 crore interactions in FY26; IVR offered in 12 languages; Video KYC 24x7 in 9 languages; "multilingual Voice BOT solutions"; 1600-series service numbers rolled out | S5 Virtual Channels section | DISCLOSED |
| Eva chatbot | Launched as "India's first AI-based chatbot" (annual report timeline, c.2017, year placement unclear in my extract). **No Eva volumes disclosed.** | S5 timeline | DISCLOSED (volumes NOT FOUND) |
| OnChat | Not mentioned in the annual report or 20-F. NOT FOUND | | |
| BankOne (AI/ML customer-experience hub for contact centre) | Named in 20-F as the assisted-service platform, routing and orchestration; no volumes | S6 | DISCLOSED |
| Service TAT effect of recent push | Product delivery TAT down 10-15%; service TAT down ~30% in the quarter; customer visits per resource per day up ~50% (Q2 vs Q1); savings accounts per branch per day up 19% | S2 p4 | DISCLOSED |

**Customer complaints (FY26, Annexure 6 to the Directors' Report, printed pp312-313)** [S5] DISCLOSED:

| Item | FY26 | FY25 |
|---|---|---|
| Total complaints (gross) | 9,51,222 | 7,25,047 |
| Redressed within one working day / duplicates | 3,23,417 | 2,67,581 |
| **Net reportable complaints received** | **6,27,805 (+37%)** | 4,57,466 |
| Disposed during the year | 6,23,628 | 4,55,392 |
| of which rejected by bank | 1,70,899 | 1,50,965 |
| Pending at year end (all within TAT; 105 beyond 30 days) | 20,909 | 16,306 |
| Maintainable complaints from Ombudsman office | 18,381 | 13,578 |
| Resolved in bank's favour by Ombudsman | 9,399 | 6,515 |
| Resolved via conciliation/mediation/advisory | 8,982 | 7,063 |
| Ombudsman awards against bank | Nil | Nil |
| Cases referred to Internal Ombudsman | 1,84,502 | 1,65,081 |

Top grounds of complaint FY26 (received; YoY change): Internet/mobile/electronic banking 1,71,092 (+71%); ATM/debit cards 1,45,935 (+22%); **credit cards 1,43,894 (+24%)**; loans and advances 87,341 (+35%); account opening/operation 30,519 (+45%); others 49,024 (+38%).
DERIVED: credit cards = ~22.9% of net reportable complaints; about 5.5 credit-card complaints per 100 cards outstanding (1,43,894 / 26.3 mn year-end cards; indicative because the average base is lower). Credit-card complaints are logged in a separate "Cards Business Customer Interface" system; the rest in "CRM Next" [S5 BRSR].

---

## 3. Business units, segments and organisation

### 3.1 How HDFC reports (segments in the financials)

Standalone Indian GAAP segment note (FY26, Rs crore) [S5 Note 27, printed p449-450] DISCLOSED:

| Segment | What it holds | Revenue FY26 | Result FY26 | Result FY25 | Segment assets FY26 | Segment liabilities FY26 |
|---|---|---|---|---|---|---|
| Treasury | Investments, money market, FX/derivative trading | 84,337 | 21,142 | 4,605 | 11,49,929 | 98,274 |
| Retail banking: Non-digital | Branch network, deposits, retail loans incl. housing, cards sit in Other | 3,01,843 | 32,028 | 27,309 | 15,80,749 | 25,28,643 |
| Retail banking: Digital banking (DBUs) | Digital Banking Units only | 10 | (1.6) | 0.04 | 138 | 147 |
| Wholesale banking | Large corporates, emerging corporates, PSUs, FIs, medium enterprises, plus deposits from wholesale entities | 1,74,506 | 33,948 | 44,544 | 14,99,816 | 11,30,276 |
| Other banking operations | Credit cards, debit cards, third-party product distribution, primary dealership | 36,841 | 10,416 | 14,364 | 1,12,867 | 3,998 |
| Total (before unallocated) | | 5,97,538 (inter-segment 2,27,484; external income 3,70,055) | 97,533 | 90,822 | 43,43,500 | 37,61,337 |

Reading: FY26 result shifted toward Retail (+17%) and Treasury (+359%), away from Wholesale (-24%) and Other banking (cards/distribution; -27%). Other banking is the segment where credit cards sit, so cards plus third-party distribution contributed ~10.7% of segment result in FY26 (DERIVED: 10,416/97,533) against ~15.8% in FY25. Segment results are after floating provisions (as footnoted).

Management also describes three business verticals (BRSR, FY26): **Wholesale/Corporate Banking**, **Retail Banking**, and **Commercial and Rural Banking (CRB)** (MSME, emerging corporates, commercial agriculture, small and marginal farmers) [S5 BRSR]. In the quarterly deck, loans are split Retail (mortgage + retail assets), Small and mid-market (business banking + CV), Corporate and other wholesale.

### 3.2 Internal groups and who runs them (FY26 annual report leadership page, as of 31 Mar 2026; changes noted)

| Group / function | Head (as printed) | Notes |
|---|---|---|
| MD & CEO | Anup Bagchi (from 27 Oct 2026; REPORTED start date) | Previously Sashidhar Jagdishan (to 26 Oct 2026). First external CEO. Previously MD & CEO of ICICI Prudential Life. |
| Deputy MD (asset side; credit architecture) | Kaizad Bharucha | Leaving 31 Dec 2026 (DISCLOSED on Q2 call; date per press [P3]) |
| Executive Director | V. Srinivasa Rangan | Exit date reported inconsistently (Nov 2026 vs Nov 2027); unresolved |
| Executive Director (until 18 Apr 2026) | Bhavesh Zaveri | Term ended [S5 board page] |
| Retail Assets, Rural Banking, Sustainable Livelihood (microfinance) | Arvind Vohra | Also on HDB/HSL boards. Penalised in the MSRDC matter (section 5) |
| Branch Banking, Payments Business, Virtual Channels, Integrated Liability Product Group, Marketing, Infrastructure | Ashish Parthasarthy | Printed title also lists "Treasury"; Treasury has its own head (below). **Payments Business (credit cards) reports here.** |
| Retail Branch Banking-1 (East, North, Central) | Arun Mediratta | |
| Virtual Channels, Virtual Care, Business Enhancement Unit, Channel Enablement, Infrastructure | Ashima Khanna Bhat | **Virtual Care = the incoming contact centre** (voice and text; "round-the-clock support for major retail banking products") [S5] |
| Collections, Credit Intelligence and Control, Debt Management | Prashant Ramesh Mehra | Portfolio quality, debt management and fraud framework for retail lending incl. cards, unsecured, mortgages [S5 bio] |
| Retail Credit Strategy and Control, Credit Analytics, Bureau Management, SME recovery | Sundaresan M | |
| Mortgage Business (home loans, LAP) | Sumant Vinay Rampal | |
| Business Banking, Emerging and Micro Enterprises Group | Sanjay John D'Souza | |
| Corporate Banking (large corporates, MNC, PSU), Emerging Corporate Group, Healthcare Finance | Nirav Vimal Shah | |
| Large Corporates Coverage | Ravi SSN | |
| Emerging Corporates and Healthcare Finance | Mayuresh Vasant Apte | Elevated 1 Apr 2026 |
| Transportation and Infrastructure Finance | Anil Bhavnani | |
| Realty Business Finance | Vinayak Ravindra Mavinkurve | |
| Financial Institutions, International Banking, Private Banking/Wealth, BaaS | Rakesh Kumar Singh | **Resigned; exit 28 Feb 2027** (REPORTED [P4]) |
| BaaS, Digital Ecosystem, International Banking | Abhijit Singh | Ex-HDFC Ltd CIO/digital officer |
| Digital and Customer Experience (digital banking, CX, data, process excellence) | Anjani Kumar Rathor | |
| Treasury (ALM, proprietary trading, global markets, GIFT City) | Arup Kumar Rakshit | |
| Operations, ATM and Administration | Gourab Roy | |
| Operations, Lending Vertical and Pan-India Branch Operations | N. Srinivasan | |
| CIO (Tech and Digital; AI/ML) | Ramesh Lakshminarayanan | Ex-CRISIL CTO |
| CISO | Sameer Ratolikar | |
| CMO (brand, retail marketing, customer analytics) | Ravi Santhanam | |
| CFO | Puneet Sharma from 1 Dec 2026 (ex-Axis Bank, Tata Capital CFO) | Replaced Srinivasan Vaidyanathan (retired 30 Nov 2026). REPORTED [P5] |
| Chief Credit Officer / Group CRO / Group CCO | Jimmy Tata / Sanmoy Chakrabarti / Rakesh Kumar Rajput | |
| CHRO | Vibhash Naik | |
| Internal Audit / Legal / Ethics / Finance & Taxation / Co. Secretary | Suketu Kapadia / Sudhir Kumar Jha / Prasun Singh / Vivek Capoor / Ajay Agarwal | |

Board: Chair Rajiv Kumar (appointed by board 29 Jun 2026 subject to RBI/shareholder approval; presided at the 5 Aug AGM per press [P6]). Interim chair Keki Mistry served 19 Mar to ~Jul 2026. Directors include M.D. Ranganath (ex-Infosys CFO, IT Strategy Committee) and Santhosh Keshavan (Voya CTO/COO) [S5].

Reported churn: Moneycontrol (via secondary outlets) reports 6 to 10 senior executives may exit by March 2027 as part of age-60 retirement; Macquarie flagged further exits on 10 Dec 2026; bank spokesperson called transitions "normal" [P4]. The bank has not confirmed the 6-10 number.

### 3.3 Size and FY27 agenda per unit (what I could find)

| Unit | Size | FY27 agenda (management) |
|---|---|---|
| Retail Banking (branch) | Retail loans Rs 17,378 bn (53% of AUM); 80% of deposits via branch; 9,706 branches | Rebuild SA acquisition after "mule account" guardrails; 54% of 765 districts are 2-3 pts below average share; turnaround time; same-day resolution; frontline productivity. Disbursements up 10-20% daily run rate vs Q1 [S2]. |
| Retail Assets (PL, auto/2W, gold, agri, cards/payments) | Rs 8,173 bn; +16.9% YoY (9.1% ex-FCNR leverage) | Calibrated push into higher-yield retail (PL, gold, business banking) ["calibrated approach"], AI lead-nurturing voice bots, STP credit decisioning, CQR complaint automation [S2, S5 p3]. |
| Mortgage (HDFC Ltd legacy) | Rs 9,205 bn; +7.5% YoY | Mortgage distribution to ~8,000 locations; cross-sell of liabilities/cards/insurance to ~100 mn base; disbursements ~+14% YoY in Q1 [S3 p13, S4 p11]. |
| Payments / Cards | 26.3 mn credit cards; Other banking segment revenue Rs 36,841 cr, result Rs 10,416 cr | Pixel (Gen Z, digital), business cards, EasyEMI semi-urban/rural; AI-based credit card STP ("over eight hours to approximately one minute" in some sub-processes) and cards query automation [S5, S6]. Card book growth lagging spends (2.3% vs 13%, Q1) [S3]. |
| Commercial and Rural Banking (CRB) / small and mid-market | Rs 7,061 bn (+23.5%); business banking Rs 5,259 bn (+28.1%) | ECLGS 5.0 leadership (Rs 41,000 cr disbursed by Aug'26); MSME turnaround "approximately 15 days to approximately seven to eight days" via AI-assisted workflows; "dukandar" micro-lending [S2, S6]. |
| Wholesale / Corporate | Rs 8,635 bn (+16.4%); segment result Rs 33,948 cr (down 24%) | "calibrated" growth; wallet-share/holistic relationships; trade AI (pan-India advance remittance; agentic trade platform under development) [S5 p3]. Spreads "very thin" [S3 p3]. |
| Treasury | Segment result Rs 21,142 cr; investments Rs 9,240 bn | LCR 110-120 band; "non-deposit strategies" and liability restructuring awaited from new CEO [S2]. |
| Private Banking / Wealth | SmartWealth 8.5 lakh clients | Goal-based investing, multi-language access [S5]. Head resigning Feb 2027. |
| Operations | | Shift capacity from back end to front; STP in credit and trade; AI-assisted document extraction [S2, S5]. |
| IT / Digital | CIO Ramesh L; Factory construct (Bengaluru, Mumbai, Gurugram, Guwahati) | Neev scale-up, security AI, data lakehouse, core "Lighten the Core" [S5, S6]. |
| Risk / Compliance | Independent AI risk unit as "second-line safeguard" [S4] | ECL from 1 Apr 2027; DPDP Rules 2025 compliance (72-hour breach notice) [S6]. |
| HDFC Life / insurance distribution | Third-party product fee line is 15-21% of fee income (varies by quarter) [S1 p16] | Bancassurance commission-cut response; Bagchi (ex-ICICI Pru Life) strategy on HDFC Life awaited [S2 p6]. |

---

## 4. AI and technology posture

### 4.1 Neev (DISCLOSED unless marked)

- **What:** "Neev, the Bank's in-house enterprise AI platform, provides a single access point for all AI capabilities. It unifies model access, security and usage controls" [S5 p161]. Described as an "in-house enterprise GenAI platform" [S5 p90].
- **Layers** (annual report p162): Experience layer (public website acquisition agent, KYC agent, loan acquisition, credit card); Domain agents (insurance agent, **credit card complaints, queries and requests (CQR) agent**, fixed deposit agent, KYC agent); Capability layer (Intelligent Document Retrieval System, **outbound voice, inbound voice, "Hello HDFC"**, search, knowledge service, playground, agent/tools framework); Core layer (guardrails, prompt hub, evaluation and back-testing, observability, data pipelines); Model and infrastructure layer (speech-to-text and text-to-speech, embeddings, LLMs including open-source models, vector DBs, GPUs, inference server) [S5].
- **CEO on the platform (Q4 FY26 call):** brings together "enterprise search, document extraction, voice-based agents", supports "multi-foundational and open models", unified evaluation, an independent risk unit as second-line, key components "Model Context Protocol, the Agentic Studio and Agentic Mesh"; "5 use cases in production and 14 more in development" [S4 p4].
- **Who built it:** In-house; Gurugram Factory "builds ... reusable GenAI agents that power the NEEV platform" [S5 p167]; CIO Ramesh Lakshminarayanan owns tech and AI [S5].
- **Cost and team (REPORTED, conflicting):** CIO said seed investment ~Rs 2 crore; team size reported as 40 in one outlet and 150-200 in another [P8]. Treat as unverified.
- **Named use cases and results (DISCLOSED):** (1) customer query and servicing automation, "high accuracy" on cards, phasing to home-loan and rural; (2) credit-card straight-through processing, sub-process turnaround "from over eight hours to approximately one minute"; (3) MSME working-capital acquisition from ~15 days to ~7-8 days; (4) trade processing, AI-assisted classification >80% accuracy on a key task, GenAI extraction for advance remittance for imports pan-India; (5) retail assets: first-time rejection and TAT reductions; AI lead nurturing via voice bots (under implementation); "Project CQR" complaint auto-classification integrated with CRM; AI collections bot (launched Q2 FY27) [S2, S5 p3, S6].
- **First direct-to-customer use (REPORTED):** AI calls to early-stage delinquent borrowers; humans listen in ("parallel screening"); ~2-3 weeks old at the time of the ET interview (reprint dated 4 Dec 2026). No volumes, languages or vendors given [P9].
- **Employee side:** Microsoft Copilot training modules mentioned in annual report people section [S5].
- **Counter-note (important for pitching):** The 20-F says "comparable efficiency gains and cycle-time reductions were often achieved through non-GenAI interventions" and GenAI is directed at "suitably complex use cases" [S6]. Management wants measurable TAT, accuracy and throughput, not broad deployment.

### 4.2 Other platforms and delivery model

- **Factory construct:** Bengaluru (digital channels), Mumbai (core, cloud, data), Gurugram (customer experience and GenAI), Guwahati (campus-to-corporate; opened 23 Feb 2026) [S5 pp166-168].
- **Strategy names:** "Shift-Right" and "Lighten the Core" (decoupling monoliths to microservices) [S6]; data Lakehouse live; API gateway and orchestration layer "decoupling front-end and back-end" [S4 p5].
- **Cloud:** hybrid, "industry-first common landing zone across leading cloud service providers"; NetBanking, Mobile Banking and IMPS migrated to cloud; Active-Active for 14 critical applications (Mar'26) [S6]. Cloud providers are not named in the annual report or 20-F.
- **Own apps:** New in-house engineered NetBanking and Mobile Banking; 60 mn+ registered mobile customers; OTP-less authentication, Secure Lock, Kavach, Edge Security (Q2) [S4, S2].
- **Vendors/partners:** The annual report and 20-F do not name Infosys, Accenture, Salesforce, Adobe, Google or AWS as partners. Microsoft appears only via Copilot training. A 12 Dec 2026 aggregator piece says the bank wants to build and run 60-70% of key apps in-house and mentions Backbase; I could not open the body text, so this is UNVERIFIED [P10]. Other 2026 vendor item found: CMS Info Systems won an ATM managed services mandate (6,000 ATMs, ~Rs 400 cr) [P11]. Partner list: NOT DISCLOSED.
- **Tech spend:** ~11% of opex in FY26 (~6% in FY21); ~$1 bn investment cited by CEO. Direction: "investments will be slightly muted, especially in distribution", tech continues "because security and AI is going to be a very significant part" [S3 p15].
- **Languages and voice assets:** IVR in 12 languages, Video KYC in 9 languages, "multilingual Voice BOT solutions", multilingual WhatsApp banking and public website with Indian-language content [S5]. No disclosure of which speech/LLM vendors power these.

### 4.3 What management has said about AI and headcount

- Staff will be "flat" and "probably it will start to increase over maybe three, four years' time"; back-end capacity moves to frontline and technology [S2 p14-15]. Five-to-six-year headcount CAGR ~10% vs volume growth ~18-19% [S2 p15].
- "We are consciously redeploying talent from backend functions ... to customer-facing roles" [S5 p17].
- Actual: headcount fell 3,343 in FY26 and a further ~1,069 in H1 FY27 (211,178 to 210,109) (DERIVED from S6, S1).

### 4.4 Tech-risk appetite and the 2020-22 digital embargo (REPORTED)

- Early Dec 2020: RBI told HDFC Bank to halt launches under "Digital 2.0", stop sourcing new credit cards, after repeated outages. Card sourcing curbs lifted ~17 Aug 2021; all digital-launch restrictions lifted 12 Mar 2022 [P12][P13][P14].
- Evidence of lasting caution: the 20-F stresses "no capacity-related failures", Active-Active and DR drills, and says management wants "a controlled and resilient technology environment"; CEO's Q4 call credits "unequivocal support" from regulators in a crisis [S6, S4]. AI is staged via "Lighthouse" programs with logging, audit trails, human-in-the-loop and an independent risk unit; the chairman's heading is "AI with guardrails" [S5].
- Implication for vendors (my inference, not management's): expect long evaluation, on-prem/in-bank hosting of models and data, preference for building on Neev rather than buying stand-alone point solutions.

---

## 5. Pain points and pressures in FY27 (with evidence)

| Pressure | Evidence | Status |
|---|---|---|
| **Deposit competition and liability mix** | CASA down to 32% (38% in Sep'23); time deposits +22.8% vs CASA +10.8%; 1.3 of 1.57 tn QoQ growth was time deposits; "non-granular side ... rates have continued to remain elevated" (CEO, Jul'26); household deposits growing "one of the lowest" in system; inherited HDFC Ltd borrowing maturities ~Rs 2.6 lakh cr replaced with time deposits [S1, S2, S3] | DISCLOSED |
| **LCR near floor** | 113% vs 110-120 band; outflows of "large deposits" masked retail momentum; mgmt: LCR "an important kind of a floor" for loan growth [S2 pp14-16] | DISCLOSED |
| **Margin pressure** | NIM 3.16% (total assets) / 3.32% (IEA) in Q2 FY27; FY26 3.34% on average assets; assets repriced faster than deposits after 125 bps of repo cuts; borrowings 11% of liabilities; FCNR(B) cost drag [S1, S2, S4] | DISCLOSED |
| **Profit growth lagging balance sheet** | Q2 PAT +4.7% YoY vs AUM +15.3%; analyst pushback (Macquarie) on earnings lagging; CFO: adjusted ~9.8% for one-offs [S1, S3 p10] | DISCLOSED |
| **Unsecured / card book lag** | Card book ~2.3% growth vs spends ~13% (Q1 FY27); PL growth single digit; unsecured PCR "mid-70s or higher"; ECL floors (1% stage 1 unsecured) from 1 Apr 2027 [S3 pp11-14]. No card-specific NPA disclosed in my sources. | DISCLOSED |
| **Complaints and service friction** | Net reportable complaints +37% to 6.28 lakh; internet/mobile banking +71%; credit cards +24%; CEO letter: "Cyber frauds and dispute resolution are the two main areas of concern" [S5] | DISCLOSED |
| **Digital fraud / mule accounts** | Account-acquisition slowed in FY24-26 for quality guardrails (CEO, Jul'26); new Secure Lock/Kavach/Edge Security [S3 p6, S2 p4] | DISCLOSED |
| **Mis-selling / conduct / RBI penalties** | RBI penalties: 10 Sep 2024 Rs 1.0 cr (gifts to depositors, ineligible-entity SA accounts, contacting customers outside 7am-7pm); 26 Mar 2025 Rs 0.75 cr (KYC risk categorisation, multiple customer IDs); 11 Jul 2025 Rs 0.05 cr (FEMA loan); 28 Nov 2025 Rs 0.91 cr (permissible business forms, interest rate on advances, outsourcing code, KYC). DFSA (Dubai) prohibited new-client business at DIFC branch from 25 Sep 2025 ("not material"). NCDRC order 23 Mar 2026 on Dubai-branch investor complaints [S6, S4]. | DISCLOSED |
| **MSRDC deposit matter** | Media reports in May 2026 alleged ~Rs 45 cr paid (booked as marketing) to win deposits in 2017/2021; special committee of independent directors found "business overreach rather than any mala fide action"; Rs 1 lakh penalties on CEO, CFO and Retail Assets head, warning letters to others (board meeting 23 Jul 2026; RBI informed) [P15][P16]. The bank denied wrongdoing initially. | REPORTED |
| **Governance and leadership churn** | Chairman Atanu Chakraborty resigned 18 Mar 2026 citing practices "not in congruence with his personal values" (per AR); external review (Wilson Sonsini, Wadia Ghandy per press) found claims not substantiated (26 Jun) but he disputed the process [S5, P17]; CEO term not renewed; CFO, DMD, group head exits; Macquarie flags more exits [P4]. Q2 call: governance matters "settled completely" (outgoing CEO) | DISCLOSED / REPORTED |
| **Frontline attrition** | 23.1% FY26 (down from 34.2% FY23), 49,214 exits, ~45,000 of them non-supervisory staff by the printed table | DISCLOSED (S5 pp177-179) |
| **Bancassurance fee risk** | Draft IRDAI norms; third-party fee growth only ~3.5% in FY26 (analyst figure on call) [S2, S4] | DISCLOSED |
| **PSL shortfall; ECL transition; Basel standardised approach from 1 Apr 2027** | [S2 p17, S6] | DISCLOSED |
| **Outsourcing and third-party risk** | 20-F lists reliance on call-centre, collections and other third parties and data-protection exposure; DPDP Rules 2025 | DISCLOSED (S6) |

---

## 6. Gaps I could not fill (do not estimate)

1. **Bagchi's strategy and any FY27/FY28 targets.** Promised "in probably a month's time" (said 17 Oct). No document, analyst meet or interview found up to 13 Dec 2026. No numeric FY27 guidance for loan growth, cost-to-income, ROA, credit cost.
2. **Q3 FY27 numbers** (Oct to Dec): not yet released (Q3 business update normally early January; results mid-January 2027).
3. **Official CD ratio** in the Q2 deck. Only my DERIVED ~96%.
4. **Credit cards:** cards in force at Sep'26, RBI-based market share of cards in force, card spend in rupees, card NPAs and card book size separately from PL.
5. **Contact-centre volumes:** call volumes, AHT, containment/IVR deflection, Eva and OnChat volumes, WhatsApp chat counts beyond "1 crore MAU". Only the "~23 crore interactions" for the whole virtual channel in FY26.
6. **Number of legacy HDFC Ltd customers** (only penetration percentages).
7. **ATMs and cards at Sep'26**, Sep'26 attrition, complaints for H1 FY27 (complaint disclosure is annual).
8. **Tech partner list** (Infosys, Accenture, Salesforce, Adobe, Microsoft, Google, AWS): not named in the annual report or 20-F; no confirmed deals found. Cloud providers unnamed. Which speech/LLM models run inside Neev is not disclosed.
9. **Verbatim AGM remarks** (5 Aug 2026). The NSE AGM-outcome PDF fetch timed out; only a press summary (Whalesbook) was usable.
10. **Fee/opex split** of tech spend in rupees (derived ~Rs 8,000 cr only) and employee cost for Q2 (read from chart).
11. **Fate of the "5 production / 14 development" count after April 2026.** The Q1 and Q2 calls speak of "lighthouse programs" going into production "during the course of the year" but give no new count.

---

## Source list

**Primary (DISCLOSED)**
- [S1] HDFC Bank Q2 FY27 Earnings Presentation (17 Oct 2026): https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2026-2027/quarter-2/q2fy27-earnings-presentation.pdf
- [S2] Q2 FY27 earnings call transcript, 17 Oct 2026 (filed with exchanges 23 Oct 2026): https://nsearchives.nseindia.com/corporate/HDFCBANK_23102026224657_SEintimationTranscriptofearningscall17oct2026.pdf
- [S3] Q1 FY27 earnings call transcript, 18 Jul 2026: https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2026-2027/quarter-1/hdfc-bank-earnings-jul18-2026.pdf
- [S4] Q4 and FY26 earnings call transcript, 18 Apr 2026 (filed 24 Apr 2026): https://nsearchives.nseindia.com/corporate/HDFCBANK_24042026154113_SEintimationTranscriptofearningscall18April2026.pdf
- [S5] Integrated Annual Report 2025-26: https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf
- [S6] Form 20-F for FY26 (SEC): https://www.sec.gov/Archives/edgar/data/0001144967/000119312526322004/d88195d20f.htm
- [S7] Investor call on chairman's resignation, 19 Mar 2026: https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/investor-meet/2026/Transcript_19Mar_26.pdf
- AGM outcome filing (not retrieved): https://nsearchives.nseindia.com/corporate/HDFCBANK_05082026205958_AGM_outcome_cover_letter_2026.pdf

**Press / analyst (REPORTED)**
- [P1] Anup Bagchi succeeds Jagdishan (effective 27 Oct 2026): https://www.zeebiz.com/companies/news-anup-bagchi-to-succeed-sashidhar-jagdishan-as-hdfc-bank-md-ceo-from-october-27-403222 and https://www.theasianbanker.com/updates-and-articles/anup-bagchi-succeeds-sashidhar-jagdishan-as-hdfc-bank-ceo-as-post-merger-profitability-comes-into-focus
- [P2] Bagchi appointment (IBS Intelligence): https://ibsintelligence.com/ibsi-news/hdfc-bank-appoints-anup-bagchi-as-md-and-ceo/
- [P3] Kaizad Bharucha to exit 31 Dec 2026: https://www.tradingview.com/news/moodys:ec92fde014569:0-hdfc-bank-deputy-md-kaizad-bharucha-to-exit-on-december-31/
- [P4] Senior exits and reshuffle: https://www.business-standard.com/industry/banking/next-hdfc-ceo-s-1st-task-a-new-team-amid-exits-of-veteran-executives-126101800557_1.html ; https://www.tradingview.com/news/moneycontrol:84d20cf5d094b:0-hdfc-bank-s-top-brass-likely-to-see-a-rejig-by-march-as-some-senior-executives-retire/ ; https://www.reputetoday.com/article/hdfc-bank-senior-executive-rakesh-k-singh-to-step-down-in-february-2027-amid-leadership-reshuffle/12412/
- [P5] CFO change: https://www.sahi.com/news/hdfc-bank-appoints-puneet-sharma-as-cfo-effective-december-1-replacing-retiring-srinivasan-vaidyanathan
- [P6] AGM 2026 (Whalesbook): https://www.whalesbook.com/news/English/bankingfinance/HDFC-Bank-CEO-Eyes-3-Year-Tech-Focus-Amid-Governance-Scrutiny/6a733e8c3b2431b25584fc29 ; AGM schedule: https://scanx.trade/stock-market-news/companies/hdfc-bank-schedules-32nd-agm-for-august-5-via-video-conference/44012762
- [P7] Unverified "six priorities / 30% cost-to-income" piece: https://www.ibtimes.co.in/anup-bagchi-hdfc-bank-can-outsider-fix-indias-most-complex-lender-907019
- [P8] Neev cost/team claims: https://www.storyboard18.com/brand-marketing/hdfc-bank-built-ai-platform-neev-with-%E2%82%B92-crore-says-cio-105520.htm ; https://askfuzz.ai/discover/news/banking/hdfc-bank-built-ai-platform-neev-for-2-crore-challenges-big-budget-myth
- [P9] AI collection calls on Neev (ET interview, reprint 4 Dec 2026): https://thefifthskill.com/banks-nbfcs-begin-to-deploy-ai-bots-for-debt-collection/
- [P10] In-sourcing report, unverified body text: https://www.cysecurity.news/2026/12/hdfc-bank-to-build-more-of-its-core.html
- [P11] CMS Info Systems ATM mandate: https://www.business-standard.com/companies/news/cms-info-systems-bags-rs-400-crore-atm-outsourcing-deal-from-hdfc-126051000610_1.html
- [P12] Dec 2020 RBI curbs: https://www.business-standard.com/article/finance/halt-digital-launches-stop-selling-new-credit-cards-rbi-tells-hdfc-bank-120120300354_1.html
- [P13] Aug 2021 card curbs lifted: https://www.business-standard.com/amp/article/finance/hdfc-bank-can-start-issuing-credit-cards-again-as-rbi-eases-curbs-121081701359_1.html
- [P14] Mar 2022 digital curbs lifted: https://www.business-standard.com/amp/article/finance/rbi-lifts-all-restrictions-on-hdfc-bank-s-new-digital-launches-122031200530_1.html
- [P15] MSRDC penalties (People Matters): https://www.peoplematters.in/news/business/hdfc-bank-imposes-indian-rupee1-lakh-penalty-on-ceo-and-cfo-heres-why-51077
- [P16] MSRDC penalties (Moneylife; page blocked, search snippet only): https://www.moneylife.in/article/hdfc-bank-board-penalises-ceo-cfo-over-msrdc-deposit-deal-says-it-was-business-overreach-not-fraud/81173.html
- [P17] External legal review: https://www.businesstoday.in/markets/stocks/story/hdfc-bank-shares-in-focus-legal-review-found-no-evidence-backing-atanu-chakrabortys-claims-539599-2026-06-29 ; https://www.brecorder.com/news/amp/40427424
- Q2 FY27 summaries consulted for cross-check only: https://www.sovrenn.com/knowledge/hdfc-bank-concall-q2-fy27-results-18-8-deposit-growth-ai-integration-upward-margin-trajectory ; https://compoundingai.in/market-news/hdfcbank-q2-fy27-earnings-call
