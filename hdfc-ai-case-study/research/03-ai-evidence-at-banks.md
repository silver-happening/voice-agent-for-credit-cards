# 03. AI evidence at banks: what has been measurably achieved, by business unit and KPI

Research date: 13 December 2026 (FY27 = Apr 2026 to Mar 2027). Thread: evidence base and industry direction only. HDFC priorities, unit KPIs and Sarvam product stack are covered in files 01, 02 and by other agents.

## How to read this file

**Source-type labels (who is making the claim):**
- **BANK** = disclosed by the bank itself (annual report, earnings call, investor day, bank newsroom). Best evidence.
- **EXEC-PRESS** = a bank executive quoted in press or at a conference (bank-origin, but not a filed document).
- **VENDOR** = published by a vendor or partner (Gupshup, Gnani, Google, OpenAI etc.). Treat as marketing until a bank confirms.
- **CONSULTANT** = BCG, McKinsey, Accenture, Evident. Often unnamed banks or projections.
- **AGGREGATOR** = blog or tracker. Used only as a lead; flagged.

**Verification status:**
- **[R]** = I opened the page or PDF and read the passage.
- **[S]** = only seen in a search-result summary (not opened or page blocked). Re-verify before putting on a slide.

Two things to know about the evidence: (1) very few banks publish a clean before/after KPI with a control group; most disclose adoption, volumes or "productivity" figures. (2) JPMorgan's own CEO says it does not count GenAI time savings as headcount or NPV benefit (see unit 10), so "hours saved" numbers should be treated as capacity, not P&L.

---

## Top 15 strongest quantified cases (quick reference)

| # | Bank | Unit / KPI | Number | Label |
|---|------|-----------|--------|-------|
| 1 | IDFC FIRST Bank (India), FY26 | Collections / sales productivity | Sales voice bots ~1.5x human-assisted outbound productivity; collections bots 0.7x to 1.0x in early-delinquency buckets | BANK [R] |
| 2 | Bajaj Finance (India), FY26 | Retail lending, service / voice and text bots | Over Rs 5,520 cr personal loans disbursed via bots in FY26; ~65% of IVR and chat resolutions by AI; desk headcount 91 to 30 | BANK (annual report via analyst summary) [S] |
| 3 | JPMorgan Chase (US), 2025 | Ops / fraud / service | Servicing calls per account down ~30%; accounts serviced per ops head +25%; fraud cost flat in bps despite 12% CAGR in attack rate; ops headcount to trend down ~10% in 5 years | BANK [R] |
| 4 | Axis Bank (India), FY26 | Employee service / lending TAT | ADI GenAI assistant resolves >81% of branch-level employee queries (84,000 users); tractor-loan digital journey TAT down 55%; target AI on >50% of calls by FY27 | BANK [R] |
| 5 | DBS (Singapore), 2025/H1 2026 | Group value / service | ~S$1bn economic value from analytics and AI in 2025 (S$750m in 2024); digibot resolves 9 in 10 queries digitally; DBS Joy CSAT +17%, calls/emails -7% | BANK [R] (value figure per The Asian Banker via Welcome.AI) |
| 6 | Tata Capital (India), Q4 FY26 | SME underwriting / collections / ops | Credit-memo prep 2 days to 20 minutes; underwriting productivity +30%; AI early-bucket calling collects 30% of EMIs in pool; ops productivity +35% | BANK (earnings call via analyst summary) [S] |
| 7 | HSBC (UK) | AML | 2x to 4x more true positive risk; alerts down >60% | BANK/VENDOR (Google release quoting HSBC) [R] |
| 8 | Commonwealth Bank of Australia, 1H FY26 | Fraud / scams | Customer fraud/scam losses down 20%+ vs prior period; agentic fraud-rule agent built in 3 months | BANK [R, press] |
| 9 | NatWest (UK), 2025 | Service / engineering / RM | 70,000+ hours saved in Retail; ~35% of code written by 12,000+ AI-assisted coders; RM time with customers +30% | BANK [R] |
| 10 | Lloyds (UK), 2025 | Group value | GenAI benefit ~GBP 50m in 2025, targeting >GBP 100m in 2026; complaint categorisation 5 minutes to ~1 second; coding time halved | BANK/EXEC-PRESS [R] |
| 11 | Capital One (US), 2025 | Cross-sell (auto leads) | Chat Concierge converts leads to buyers 55% better than a leading competitor tool; latency cut 5x | EXEC-PRESS (Fortune) [R] |
| 12 | Klarna (Sweden), 2024 | Service | AI handled 2.3M chats (two-thirds) in month 1; resolution 11 min to <2 min; est. $40M profit gain (then partly reversed in 2025, see cautionary section) | BANK [S/R] |
| 13 | BBVA (Spain), 2025/26 | Employee productivity | >100,000 users, ~3 hrs/week saved per user, 20,000 custom GPTs; Peru assistant query handling 7.5 min to ~1 min | VENDOR (OpenAI case study) [R] |
| 14 | RBI Innovation Hub, MuleHunter.AI (India) | Fraud / mule accounts | Live in 26 banks (Mar 2026 Lok Sabha); Canara Bank reported ~95% accuracy | GOVT/BANK [S] |
| 15 | Morgan Stanley (US) | Wealth / advisor copilot | >98% of advisor teams use the assistant; document access 20% to 80%; corpus 100,000 documents | BANK via OpenAI case study [R] |

---

## 1. Deposit growth and retail liabilities (account opening, activation, CASA, next-best-action, RM productivity)

**Honest headline: I found no bank-disclosed CASA or deposit uplift attributed to an AI engine.** Axis, HDFC and TD all report deposit growth but none attribute it to AI or personalisation. What exists is RM-productivity, cross-sell, onboarding-time and conversion evidence.

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| BMO | Canada | Personalized Client Offers (AI-driven offers) | 2025 | ~$60M annualised revenue; 3% lift in sales revenue | [Evident, Inside the 2026 AI Index](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index) | BANK via CONSULTANT [R] |
| NatWest | UK | AI summarisation for RMs (Private Banking, Wealth) | 2025 | RMs get 30% more time for customer conversations | [NatWest Group, Feb 2026](https://www.natwestgroup.com/news-and-insights/latest-stories/ai-and-data/2026/feb/being-a-trusted-partner-for-tomorrows-banking-through-technology.html) | BANK [R] |
| JPMorgan Chase | US | Self-serve, digital, AI servicing in consumer bank | 2025 | Accounts serviced per ops headcount +25%; servicing calls per account down ~30% (JPM says much is process automation, not AI alone) | [JPMC 2025 Investor Day, CCB](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/events/2025/jpmc-2025-investor-day/ccb.pdf) | BANK [R] |
| BCG (unnamed AI-first retail banks) | Global | Always-on AI relationship management | 2026 | Share of clients contacted weekly 15% to 50%; conversion up 5x to 6x in select products; cross-sell +20% to 40%; new-to-bank sales +40% from precision marketing | [BCG, How AI-first banks are rewriting retail banking](https://www.bcg.com/publications/2026/how-ai-first-banks-are-rewriting-the-rules-of-retail-banking) | CONSULTANT [R] |
| DBS | Singapore | AI in HNW/UHNW onboarding | H1 2026 | 20% more new HNW/UHNW clients onboarded; onboarding TAT -50% (per a peer comparison in a Reuters-derived report) | [Computer Weekly via search](https://www.computerweekly.com/news/366646713/OCBC-taps-agentic-AI-to-cut-private-banking-onboarding-time) | EXEC-PRESS [S] |
| Bank of Singapore (OCBC) | Singapore | HELIOS agentic AI for wealth onboarding | 2026 | Account opening 15 business days vs 30+; ~50 clients fully onboarded so far | same as above | EXEC-PRESS [S] |
| HDFC Bank | India | RMPro CRM (360 view); AI lead-nurturing voice bots for drop-offs (under implementation) | FY26 | Qualitative only: "improves digital conversions"; no numbers disclosed | [HDFC Integrated Annual Report 2025-26](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf) | BANK [R] |
| SBI | India | YONO digital account opening (not AI-specific) | FY26 | 66% of savings accounts opened via YONO; 10.02 crore registered users | [Multibagg summary of SBI FY26](https://www.multibagg.ai/market-pulse/articles/sbi-fy26-93565) | BANK via AGGREGATOR [S] |
| McKinsey (threat case) | Global | Consumer AI agents moving balances | Nov 2026 | If agents shift 5% to 10% of checking balances to higher-yield products, industry deposit profits fall ~20% | [McKinsey Global Banking Annual Review 2026 (via search summary)](https://www.mckinsey.com/capabilities/tech-and-ai/our-insights/global-banking-annual-review) | CONSULTANT [S] |

Not found: control-group evidence for AI-led account activation; AI-attributed CASA uplift at any Indian bank.

---

## 2. Retail lending (origination TAT, document processing, underwriting, cross-sell conversion)

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| Bajaj Finance | India | Conversational voice/text bots for loan sales; Vision AI document extraction; voice-log mining | FY26 | >Rs 5,520 cr personal loans disbursed via bots; 5.2 cr voice logs transcribed enabling Rs 697 cr annual disbursals; 43 document types, manual verification eliminated on >6.9 cr docs; auto-QC 44% (Q3 call: 41%, target 85-90% in ~15 months); extraction accuracy 95-96% | [India Fintech substack summarising FY26 AR](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short); [MediaNama, Q3 FY26 call](https://www.medianama.com/2026/02/223-bajaj-finance-800-ai-agents-lending-operations/) | BANK via secondary [R] |
| Bajaj Finance | India | Q3 FY26 call: AI call centre / voice-text bots | Q3 FY26 | ~Rs 1,568 cr to ~Rs 1,600 cr disbursed through AI call centre; +Rs 325 cr from voice-data conversion; 20M calls transcribed; 5.2 lakh customers text-to-data generating 100,000 offers | MediaNama above | BANK (call) [R] |
| Tata Capital | India | SME credit-memo AI; document intelligence | Q4 FY26 | Credit-memo prep 2 days to 20 min; underwriting productivity +30%; 85% adoption; >2 crore docs processed; cost-to-income 38.3% (down 335 bps, all drivers combined) | [India Fintech substack, Tata Capital Q4 call 23 Apr 2026](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short) | BANK via secondary [R] |
| SBI | India | AI/Business Rule Engine underwriting of MSME loans up to Rs 5 cr (GST, bureau, account data); LLM-based cheque processing | FY26 | ~Rs 1 lakh crore (~Rs 1 trillion) MSME loans underwritten with AI in FY26; cheques up to Rs 10,000 (~25% of cheque volume) fully straight-through. TAT, accuracy and cost impact NOT stated; SBI says it has not quantified cost-to-income effect | [IBEF / PTI, 13 Aug 2026](https://www.ibef.org/news/sbi-uses-ai-to-underwrite-nearly-us-11-32-billion-in-msme-loans-in-fy26) | EXEC-PRESS [R] |
| Axis Bank | India | Digital tractor-loan journey; AI-assisted coding of journeys | FY26 | Tractor loans: TAT -55%, ~75% market-share increase YoY (AI attribution not explicit); digital journeys that took 4-5 weeks to build now <1 day | [Axis Integrated Annual Report 2025-26](https://www.axis.bank.in/docs/default-source/annual-reports/for-axis-bank/annual-report-for-the-year-2025-2026.pdf) | BANK [R] |
| IDFC FIRST | India | QR-based instant decisioning (consumer durables, 2W, used car); digital mandates; AA and digital CPV | FY26 | Digital mandate penetration >95% across retail assets; Retail/Rural/MSME funded book >Rs 2.3 trn; >1.3M new-to-credit urban customers onboarded. AI attribution is partial | [IDFC FIRST Integrated Report 2025-26](https://www.idfcfirst.bank.in/content/dam/idfcfirstbank/pdf/annual-report/Integrated-Annual-Report-FY-2025-2026.pdf) | BANK [R] |
| HDFC Bank | India | Business Rule Engine, AI document processing (scan-based validation), voice-bot lead nurturing | FY26 | "Accuracy up, processing time down, faster disbursement" with no numbers | HDFC AR above | BANK [R] |
| TD Bank | Canada | First agentic mortgage tool | 2026 | Saves 15 hours per mortgage | [Evident](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index) | BANK via CONSULTANT [R] |
| Capital One | US | Chat Concierge multi-agent on auto-dealer sites | 2025 | Leads converted to buyers 55% better than a leading competitor tool; latency reduced 5x since launch | [Fortune, 15 Dec 2025](https://fortune.com/2025/12/15/agentic-artificial-intelligence-automation-capital-one/) | EXEC-PRESS [R] |
| BCG-FICCI-IBA (projection) | India | AI agents across credit journey | Aug 2026 | Potential credit TAT -50% to -90%; >95% first-time-right; opex -40% to -60%; credit mortality -20% to -30%. Projections, not results | [Webindia123 report of FIBAC 2026](https://news.webindia123.com/news/Articles/Business/20260812/4486337.html) | CONSULTANT [R] |
| BCG (unnamed) | Global | Agentic credit processes | 2026 | Time-to-quote 5x to 10x faster | BCG AI-first article above | CONSULTANT [R] |

Unverified lead worth not using: a trade roundup says an HDFC "underwriting system cut credit turnaround ~40%" and conversational systems resolve "64-65%" of routine queries. It is not in the annual report and the attribution to HDFC is unclear ([Analytics India Mag roundup, search summary](https://analyticsindiamag.com/ai-features/enterprises-got-serious-about-putting-ai-to-work-in-2026-14-deployments-that-prove-it)) [S].

---

## 3. Cards and payments (activation, spend, retention, fraud)

**Honest headline: no bank-disclosed, independently measured card-activation, spend or retention lift from AI found.** Indian vendor pages claim activation rising from 35-45% to 58-72% with voice nudges, but name no bank and show no method (treat as VENDOR claim, do not cite). Fraud is where the real numbers are.

| Bank / entity | Country | Deployed | Year | Measured outcome | Source | Label |
|---------------|---------|----------|------|------------------|--------|-------|
| JPMorgan Chase | US | AI/ML fraud models | 2025 | Cost of fraud in bps flat over five years despite 12% CAGR in attack rate ("AI a very significant part") | [JPMC Investor Day 2025, CCB](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/events/2025/jpmc-2025-investor-day/ccb.pdf) | BANK [R] |
| JPMorgan Chase | US | Payments: LLM validation screening | 2023 (older) | Account validation rejection rates cut 15% to 20% | [J.P. Morgan Insights](https://www.jpmorgan.com/insights/payments/security-trust/ai-payments-efficiency-fraud-reduction) | BANK [R] |
| JPMorgan Chase | US | Fraud/scam claim rates | 2025 | Down 21% YoY across payment methods (letter credits models for suspicious logins; not explicitly AI) | [Marianne Lake letter, 2025 AR](https://www.jpmorganchase.com/ir/annual-report/2025/ar-ceo-letter-marianne-lake) | BANK [R] |
| Commonwealth Bank | Australia | AI fraud detection (80M+ signals/day); agentic fraud agent (Apr 2026) | 1H FY26 | Scam/fraud losses down 20% vs prior corresponding period; agent built in 3 months | [Capital Brief, 24 Apr 2026](https://www.capitalbrief.com/briefing/commonwealth-bank-builds-new-ai-agent-to-combat-fraud-f660e73d-bd9f-4c77-9e46-bc45c619c9a1/) | BANK/EXEC-PRESS [R] |
| Visa | Global | Hundreds of AI risk models | 2023/2024 | $40B of fraud blocked (period varies by source: CNBC says Oct 2022 to Sep 2023; Visa page frames as 2024) | [Visa](https://corporate.visa.com/en/sites/visa-perspectives/security-trust/ai-and-trust-at-scale.html); [CNBC](https://www.cnbc.com/2024/07/26/ai-and-machine-learning-helped-visa-combat-40-billion-in-fraud-activity.html) | VENDOR (network) [S] |
| HDFC Bank | India | Automated workflows in card processing; "Credit Card CQR" agent and card complaints agent on Neev | FY26 | Qualitative only | HDFC AR above | BANK [R] |
| NPCI | India | Hello! UPI (voice-enabled UPI via Bhashini + AI4Bharat IIT Madras; Hindi and English at launch) | launched 2023-24 | **No usage or volume figure found.** Language expansion claims (10 languages) come from a low-authority blog | [Forrester blog](https://www.forrester.com/blogs/npcis-hello-upi-ready-to-transforms-digital-payments-in-india); search summary | GOVT [S] |

Not found: bank-disclosed card-spend uplift from personalisation; card-retention uplift; card-activation uplift.

---

## 4. MSME / rural / agri banking (thin-file credit, vernacular and voice onboarding)

**Honest headline: strong evidence on volume underwritten (SBI), little on thin-file approval/default outcomes, and no bank pilot results found for voice-based KCC/agri onboarding.**

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| SBI | India | AI-based MSME underwriting (Business Rule Engine; GST, bureau, account data) | FY26 | ~Rs 1 lakh crore MSME loans (<= Rs 5 cr) underwritten for new-to-bank and existing customers | [IBEF/PTI](https://www.ibef.org/news/sbi-uses-ai-to-underwrite-nearly-us-11-32-billion-in-msme-loans-in-fy26) | EXEC-PRESS [R] |
| Mahindra Finance + Sarvam | India | Voice agents in 12 Indian languages for rural/semi-urban customers: sales cross-sell, collections lifecycle, field feedback | Sep 2026 | >1 crore (10M) calls completed. **No completion, conversion or recovery figures published** | [Sarvam case study](https://www.sarvam.ai/stories/mahindra-finance-voice-agents); [Inc42](https://inc42.com/buzz/gff-2026-fintech-ai-partnerships-take-the-centre-stage-on-day-2/) | VENDOR/partner + company [R] |
| IDFC FIRST | India | Generative-AI voice bots with Hindi, English, multiple vernaculars; AA and digital CPV | FY26 | See unit 6; onboarded >1.3M NTC urban customers; book >Rs 2.3 trn | IDFC AR above | BANK [R] |
| Axis Bank | India | Digital MSME journeys; Bharat Banking | FY26 | >94% digital adoption in Bharat Banking; 84% volume adoption in SBB working capital; tractor-loan TAT -55% | Axis AR above | BANK [R] |
| PNB + Digital India BHASHINI | India | MoU (15 Jul 2026): voice/text in chosen Indian language across PNB digital channels (ASR, translation, TTS) | 2026 | Plan only; no rollout dates, no outcomes. RBI-BHASHINI MoU (23 Feb 2026) to build "Banking BHASHINI" for all 22 scheduled languages | [Organiser, 30 Jul 2026](https://organiser.org/2026/07/30/372660/bharat/bhashini-pnb-pact-destined-to-take-multilingual-ai-powered-banking-to-every-indian/) | GOVT/press [R] |
| Upstart (not a bank) | US | AI underwriting | 2019-26 | Self-reported: 27% more approvals at 16% lower APR (CFPB no-action letter simulations, 2019); 41.4% more approvals (Upstart consumer page) | [Upstart](https://www.upstart.com/learn/how-upstart-works/) | VENDOR [S] |
| Gnani.ai / Manappuram Finance | India | Voice AI collections on gold loans | 2026 | Collection cost -64.8% | [Gnani](https://www.gnani.ai/industries/banking-and-lending) | VENDOR [R] |

Counterweight: SIDBI-CIBIL MSME Pulse (cited in a search summary) says early delinquencies on unsecured business loans from March 2025 were 2.9x the overall book ([S]). Only 41% of registered MSMEs have accessed formal credit [S]. Not found: published thin-file approval or default results from an Indian bank's AI model.

---

## 5. Customer service / contact centre (containment, cost per contact, CSAT, voice bots, agent assist)

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| Bajaj Finance | India | GenAI chat, IVR automation, voice/text bots | FY26 | ~65% of IVR+chat resolutions by AI; IVR ~19M calls/yr with agent transfers 75,000 to ~31,000 and desk headcount 91 to 30; GenAI chat ~5.7M monthly users, ~90% reduction in service volumes across 56 request types, 96% self-service adoption; 48% of servicing via voice/text bots (Q3 call) | [India Fintech substack](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short); [MediaNama](https://www.medianama.com/2026/02/223-bajaj-finance-800-ai-agents-lending-operations/) | BANK via secondary [R] |
| IDFC FIRST | India | Journey simplification, self-service, Knowledge.AI for frontline, GenAI voice bots | FY26 | Monthly call volumes down to ~one-third in 18 months; complaints -16%, service requests -20%, emails -39% YoY. Bank attributes to journey simplification plus digital self-service (not AI alone) | IDFC AR above | BANK [R] |
| Axis Bank | India | Aha! chatbot/WhatsApp; ADI internal assistant; AI in call centres | FY26 | ~100M Aha! conversations in FY26; ADI supports 84,000 staff, resolves >81% of branch-level queries (~33,000 monthly users); target AI to cover >50% of calls by FY27 | Axis AR above | BANK [R] |
| ICICI Bank | India | >100 autonomous bots on inbound comms; GenAI call/email/chat summaries; AI draft email replies; chatbots (iPAL) for self-service; classification of SR vs complaint | FY26 | Qualitative only: "faster resolution". No numbers in AR | [ICICI Annual Report 2025-26 (SEC 6-K exhibit)](https://www.sec.gov/Archives/edgar/data/0001103838/000095010326011004/dp250272_ex9901.pdf) | BANK [R] |
| HDFC Bank | India | EVA chatbot (since 2017, "India's first AI-based chatbot"); IVR and multilingual voice bots; GenAI CQR for complaints | FY26 | Virtual Channel ~23 crore interactions in the year; no containment or cost-per-contact figure. A newsletter claim of 3M EVA queries/month is unverified | HDFC AR above | BANK [R] |
| Kotak Mahindra Bank | India | Keya voice/text bots (Gupshup, Nuance) | 2023-25 | Vendor: 93% accuracy over 95,000+ Q&As; >1M service requests/month; Nuance: >87% intent accuracy. Kotak exec: same headcount handles 20-30% more corporate servicing volume | [Gupshup](https://www.gupshup.ai/resources/case-studies/kotak-mahindra-bank-leverages-omnichannel-conversational-support/) | VENDOR / EXEC-PRESS [S] |
| Bank of Baroda (via Gnani) | India | Voice biometrics authentication | 2026 | 50 s saved per call, cost per call -15%, CSAT +24%; Union Bank of India 92% first-call resolution (on-prem) | [Gnani](https://www.gnani.ai/industries/banking-and-lending) | VENDOR [R] |
| DBS | Singapore | digibot (consumers), DBS Joy (corporate/SME, agentic from Jul 2026) | H1 2026 | digibot: 9 in 10 queries resolved digitally without follow-up call; >10M users in SG/HK/TW. Joy (Singapore): chats +22%, active users +61%, calls/emails -7%, CSAT +17% | [DBS newsroom, 28 Jul 2026](https://www.dbs.com/newsroom/DBS_Gen_AI_enabled_virtual_assistants_reach_10_million_customers_and_go_agentic) | BANK [R] |
| Bank of America | US | Erica; Erica for Employees | 2025 | Erica passed 3B client interactions (Aug 2025); >90% of employees use Erica for Employees; IT service-desk calls down 50% (American Banker later cites 55%) | [BofA newsroom](https://newsroom.bankofamerica.com/content/newsroom/press-releases/2025/08/a-decade-of-ai-innovation--bofa-s-virtual-assistant-erica-surpas) | BANK [S] |
| Wells Fargo | US | Fargo (Google Dialogflow-based) | 2026 | Passed 1 billion interactions in under 3 years; >3M Spanish-speaking customers used it >160M times | [Finextra blog citing WF](https://www.finextra.com/blogposting/33544/ai-in-banking-has-changed-the-data-underneath-is-now-the-real-limit-of-2027) | BANK via blog [S] |
| NatWest | UK | Cora GenAI journeys; call summaries; complaint responses | 2025 | Cora GenAI journeys 4 to 21; 70,000+ hours saved in Retail; 25,000 customers get agentic assistant (Q1 2026) | NatWest Feb 2026 page above | BANK [R] |
| Lloyds | UK | AI complaint categorisation | 2025 | Categorisation 5 min to ~1 sec | [Resultsense citing Guardian](https://www.resultsense.com/news/2026-01-30-lloyds-ceo-ai-reskilling-warning) | EXEC-PRESS [R] |
| Klarna | Sweden | OpenAI assistant | Feb 2024 | 2.3M chats in a month (two-thirds of chats), resolution 11 min to <2 min, 25% fewer repeat inquiries, CSAT "on par" with humans, est. $40M profit gain. See reversal below | [Klarna release](https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/) | BANK/FINTECH-claimed [S] |
| BBVA Peru | Peru | Internal AI assistant for 3,000+ employees | 2026 | Query handling time ~7.5 min to ~1 min (-80%) | [OpenAI, BBVA](https://openai.com/index/bbva/) | VENDOR [R] |
| BCG (unnamed) | Global | Voice bots | 2026 | Handle ~70% of outbound human call volume at ~1/5 cost | BCG AI-first article | CONSULTANT [R] |
| ING | Netherlands | GenAI chatbot (QuantumBlack) | 2023 | Pilot to 10% of NL customers; ~20% better resolution vs classic bot; ~85,000 interactions/week. No 2026 update found | [Econsultancy](https://econsultancy.com/genai-customer-service-results-verizon-ing-united-airlines/) | VENDOR/press [S] |
| Nubank | Brazil | LLM agent assist, OpenAI partnership | 2025 | Founder claim: cost to serve ~3% of an incumbent's (podcast, not audited). Unverified claims of 2.3x faster resolution | [Scuttlebutt](https://daily.scuttlebutt.co/p/nubank-says-it-serves-a-customer) | EXEC-PRESS [S] |

Not found: a bank-disclosed containment rate and cost-per-contact before/after for any Indian bank's voice bot. The closest are Bajaj (65% AI resolution, desk 91 to 30) and DBS (90% digibot resolution).

---

## 6. Collections (voice bots, roll rates, cure rates, cost per collection)

**Headline: the best bank-disclosed Indian number says collections bots reach 0.7x to 1.0x of human productivity in early buckets. That is parity, not superiority, and it is the honest anchor for a case study.** No bank has published a roll-rate or cure-rate change attributable to AI.

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| IDFC FIRST | India | GenAI conversational/humanoid voice bots in sales, collections, service (Hindi, English, vernaculars) | FY26 | Collections voice bots ~0.7x to 1.0x human productivity in early-delinquency buckets, "potential to lower cost-to-collect and improve resolution"; sales bots ~1.5x human-assisted outbound; both reached human parity within first few quarters; "FY27 a pivotal year for scaled AI monetisation" | [IDFC Integrated Report 2025-26](https://www.idfcfirst.bank.in/content/dam/idfcfirstbank/pdf/annual-report/Integrated-Annual-Report-FY-2025-2026.pdf) | BANK [R] |
| Tata Capital | India | AI early-bucket calling; voice hub in 11 languages | Q4 FY26 | AI collects 30% of EMIs in its allocated pool; 90% of welcome calls automated | [India Fintech substack](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short) | BANK via secondary [R] |
| Axis Bank | India | AI bots, score-based in-housing of collections | FY26 | "Measurable, ongoing benefits" across PL, cards, business loans; reducing outsourced agency/call-centre allocations. No figure | Axis AR above | BANK [R] |
| Mahindra Finance + Sarvam | India | Voice agents: pre-due reminders through write-off and repossession-stage calls | Sep 2026 | >1 crore calls; no recovery metric published | [Sarvam](https://www.sarvam.ai/stories/mahindra-finance-voice-agents) | company/partner [R] |
| Central Bank of India (Gnani) | India | Voice AI on EMI-bounce calls | 2026 | Promise-to-pay +28% | [Gnani](https://www.gnani.ai/industries/banking-and-lending) | VENDOR [R] |
| Manappuram Finance (Gnani) | India | Gold-loan collections voice AI | 2026 | Collection cost -64.8% | same | VENDOR [R] |
| Mid-tier NBFC (Iedeo case) | India | Multilingual collections voicebot | ~2024 | Day-3 bucket recovery 34% to 41%; cost per contact Rs 62 to Rs 18 | [Iedeo](https://www.iedeo.com/case-studies/banking-collections-voicebot) | VENDOR, dated [S] |
| BCG (unnamed) | Global | AI collections agents | 2025-26 | 30% to 40% lower costs with higher cure rates; AI-first banks "up to 50%" lower collections opex | [BCG, Branches to bots](https://www.bcg.com/publications/2025/branches-to-bots-will-ai-transform-retail-banking) | CONSULTANT [R] |
| Yes Bank + Open (i-Mandate) | India | Agentic layer to prevent recurring-payment failures before debit, voice + WhatsApp in 22 languages | GFF 2026 | No figures | [Inc42](https://inc42.com/buzz/gff-2026-fintech-ai-partnerships-take-the-centre-stage-on-day-2/) | company [R] |

Regulatory and backlash lens: I found no documented consumer backlash or regulator action aimed specifically at AI voice collections in India. The risk is the general RBI recovery-conduct regime (no harassment, calling-hour limits, lender accountable for agents and vendors). One vendor says new recovery directions were notified Aug 2026 effective Jan 2027; I could not verify this against RBI text, so treat as unconfirmed [S].

---

## 7. Operations (KYC, trade finance, back office)

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| JPMorgan Chase | US | AI + process automation in consumer ops | 2025 | Ops headcount (ex Home Lending) +13% over 5 years vs business +25%; expected to trend down ~10% over next 5 years while business grows >25%; processing costs -15% (partly non-AI) | JPMC CCB Investor Day above | BANK [R] |
| JPMorgan Chase | US | KYC | 2025 | "KYC unit cost down 40% since 2022" appears only in a tracker; not confirmed in transcript | [bankingnewsai](https://www.bankingnewsai.com/banks/jpmorgan-chase/ai-statistics) | AGGREGATOR, unverified [S] |
| HDFC Bank | India | GenAI field extraction from customer documents (advance remittance for import payments, pan-India); agentic trade-processing platform in development | FY26 | "High confidence levels in extraction"; no TAT or STP number | HDFC AR above | BANK [R] |
| Axis Bank | India | "Zero-ops" automation of document checks, verification, reconciliation | FY26 | Target: AI embedded in 40% to 50% of these operational journeys in next 18 months; expects bottom-line impact in 18-24 months | Axis AR above | BANK (target) [R] |
| Bajaj Finance | India | Vision AI; face match; voice-log mining | FY26 | See unit 2. Management expects cost/productivity benefits in 12-18 months; LRS targets 50% cut in ops and service costs by FY2030 | India Fintech substack | BANK via secondary [R] |
| Tata Capital | India | 80+ operational bots | Q4 FY26 | Ops productivity +35% | India Fintech substack | BANK via secondary [R] |
| SBI | India | LLM cheque processing | FY26 | ~25% of cheque volume (<= Rs 10,000) straight-through with sampled control review | IBEF above | EXEC-PRESS [R] |
| TD Bank | Canada | Agentic mortgage tool | 2026 | 15 hours saved per mortgage | Evident | BANK via CONSULTANT [R] |
| Accenture (unnamed banks) | Global | AI copilots on legacy migration | 2025 | Development 30% faster, $20M saved, 25% less rework. A large Asian bank: 35 GenAI initiatives in 18 months, $200M productivity gains, customer query times halved | [Accenture Top Banking Trends 2026](https://www.accenture.com/content/dam/accenture/final/industry/banking/document/Banking-Top-Trends-FY26-Report-Final.pdf) | CONSULTANT [R] |
| BCG (AI-first banks) | Global | Ops redesign | 2026 | Ops turnaround -70% | BCG article | CONSULTANT [R] |

---

## 8. Risk, fraud, compliance (AML alert handling, call monitoring and mis-selling, complaints, scam detection)

| Bank / entity | Country | Deployed | Year | Measured outcome | Source | Label |
|---------------|---------|----------|------|------------------|--------|-------|
| HSBC | UK | Google AML AI (Dynamic Risk Assessment) | 2023 | 2x to 4x more true-positive risk (measured by SARs filed); alerts down >60%; analysis of billions of transactions from "several weeks" to "a few days" | [Google Cloud press release](https://www.googlecloudpresscorner.com/2023-06-21-Google-Cloud-Launches-AI-Powered-Anti-Money-Laundering-Product-for-Financial-Institutions) | BANK-measured, VENDOR-published [R] |
| RBI Innovation Hub (MuleHunter.AI) | India | ML mule-account detection, launched Dec 2024 | 2025-26 | Live in 26 banks (Lok Sabha, 16 Mar 2026), reportedly 29 (Jul 2026); Canara Bank ~95% accuracy (RBI official remark); I4C-RBIH MoU 12 May 2026 to feed suspect registry | [PIB-linked summary / search](https://taxguru.in/rbi/government-deploys-ai-combat-digital-payment-frauds-finance-ministry.html); [Clearing Post](https://clearingpost.com/insights/i4c-rbih-mulehunter-ai-banking-fraud-detection-may-2026/) | GOVT [S] |
| Commonwealth Bank | Australia | AI fraud + agentic rule-writing agent | 1H FY26 | Customer fraud/scam losses -20%+; monitors 80M+ signals daily | Capital Brief above | BANK [R] |
| JPMorgan Chase | US | Fraud models | 2025 | Fraud bps flat vs 12% CAGR attack rate; fraud/scam claims -21% YoY | JPMC sources above | BANK [R] |
| NatWest | UK | Fraud Triage Agent | 2026 | ~19,000 customer conversations handled since launch; no loss figure | [Resultsense](https://www.resultsense.com/news/2026-02-17-natwest-deploys-ai-across-customer-service-wealth-and-engineering) | press [S] |
| BCG (unnamed) | Global | AI due diligence and perpetual KYC | 2026 | Financial-crime losses down up to 50% | BCG AI-first article | CONSULTANT [R] |
| Lloyds / HDFC / ICICI / IDFC | UK / India | AI complaint classification | 2025-26 | Lloyds 5 min to 1 sec; HDFC "Project CQR" and ICICI SR-vs-complaint classification qualitative; IDFC complaints -16% YoY | sources above | BANK [R] |
| OCBC / Axis | SG / India | Call monitoring | 2026 | OCBC GenAI reviews millions of call minutes for coaching (tracker); Axis "integrated voice streaming and strengthened compliance controls" (no number) | Axis AR; [bankingnewsai OCBC](https://www.bankingnewsai.com/banks/ocbc) | AGGREGATOR / BANK [S/R] |

Not found: any bank-disclosed mis-selling-detection result (e.g., share of sales calls audited, mis-selling complaints reduced). This is a gap in the public evidence, not necessarily in practice.

Fraud threat context (secondary, treat carefully): Deloitte's Center for Financial Services puts US GenAI-enabled fraud losses at $40B by 2027 (from $12.3B in 2023); Pindrop-cited 1,300%+ rise in deepfake fraud attempts in 2024 [S, via blog roundups: [Trusona](https://www.trusona.com/blog/deepfake-fraud-statistics-2026)].

---

## 9. Wealth / private banking (advisor copilots)

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| Morgan Stanley | US | AI @ Morgan Stanley Assistant; Debrief (meeting notes); AskResearchGPT | 2024-26 | >98% of advisor teams active; document access 20% to 80%; corpus 7,000 questions to 100,000 documents; Debrief "about half an hour per meeting" saved (advisor anecdote); no firm-wide savings disclosed | [OpenAI case study](https://openai.com/index/morgan-stanley/) | BANK via VENDOR [R] |
| UBS | Switzerland | STAAT Insights | 2026 | ~90% of advisor teams; ~1,200 hours of meeting prep saved weekly | [Evident](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index) | BANK via CONSULTANT [R] |
| NatWest | UK | AI summaries for Private/Wealth RMs | 2025 | RM time with customers +30% | NatWest page above | BANK [R] |
| Bank of Singapore (OCBC) | Singapore | HELIOS agentic onboarding | 2026 | 15 vs 30+ business days; ~50 clients onboarded so far | Computer Weekly [S] | EXEC-PRESS [S] |
| DBS | Singapore | AI in HNW onboarding | H1 2026 | +20% HNW/UHNW onboarded, TAT -50% | as above | EXEC-PRESS [S] |
| HDFC Bank | India | SmartWealth platform (AI expected to improve recommendations) | FY26 | Investment products 23 to 31; SmartWealth 1.5M downloads, 8.5 lakh clients, AUM Rs 6.36 lakh crore. Not AI-attributed | [Business Today, 11 Jul 2026](https://www.businesstoday.in/technology/artificial-intelligence/story/hdfc-bank-bets-big-on-ai-with-in-house-genai-platform-neev-plans-to-transform-customer-service-lending-and-operations-542375-2026-07-11) | BANK via press [R] |
| JPMorgan | US | Advisor tools | 2025-26 | Newer advisors produce 2x the flows of 2019 cohort (ties to tools, not specifically AI); a Feb 2026 remark says tools raised advisor productivity | JPMC letter above | BANK [R] |

Not found: AI-attributed AUM or net-new-money uplift disclosed by any bank.

---

## 10. Employee productivity and software engineering

| Bank | Country | Deployed | Year | Measured outcome | Source | Label |
|------|---------|----------|------|------------------|--------|-------|
| Bajaj Finance | India | GitHub Copilot; tech dev tools | FY26 | 24% efficiency (AR); 25% to 45% tech development efficiency (Q3 call) | India Fintech substack; MediaNama | BANK via secondary [R] |
| NatWest | UK | AI coding tools | 2025 | ~35% of code written by 12,000+ coders using AI; feature delivery 4x faster than 2021; ~60,000 colleagues have AI tools | NatWest page above | BANK [R] |
| Lloyds | UK | Gen AI coding | 2025 | Time on coding tasks halved | Resultsense | EXEC-PRESS [R] |
| TD Bank | Canada | Developer tools | 2026 | 92% uptake; capacity up to 40% | Evident | BANK via CONSULTANT [R] |
| BBVA | Spain | ChatGPT Enterprise to ~120,000 staff (announced 12 Dec 2025) | 2025-26 | >100,000 users, ~3 hrs/week saved, up to 80% efficiency in selected workflows, 20,000+ custom GPTs (~4,000 used frequently) | [OpenAI, BBVA, 11 Jun 2026](https://openai.com/index/bbva/) | VENDOR [R] |
| JPMorgan Chase | US | LLM Suite | 2026 | ~150,000 weekly users; users think they save ~4 hrs/week; **Dimon: "that's not in an NPV... we don't see it in reduced headcount"**; use cases in production doubled in 2025; focus on call-centre efficiency and software engineers | [JPMC Company Update transcript, 23 Feb 2026](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/events/2026/jpmc-company-update-2026/company-update-full-event-transcript.pdf) | BANK [R] |
| Axis Bank | India | ADI (84,000 users, 81% branch query resolution); Adi HR assistant (1,400 FAQs, 52 policies); AI-assisted coding | FY26 | Digital journeys that took 4-5 weeks now <1 day; AXIOM AI operating model | Axis AR above | BANK [R] |
| HDFC Bank | India | Neev platform; GenAI Academy; i-cube HR chatbot | FY26 | 50,631 employees skilled in emerging tech; Neev initial build Rs 2 crore, ~40-person team (press) | HDFC AR; [theenterprise.news](https://theenterprise.news/cmo-corner/leadership-insight/hdfc-bank-built-its-neev-ai-platform-with-an-initial-%E2%82%B92-crore/) | BANK / press [R/S] |
| Bank of America | US | AI coding tools; Erica for Employees | 2025 | ~17,000 programmers use AI tools; secondary claim ~20% productivity lift (unverified); >90% employees use AI | [CIO Dive](https://www.ciodive.com/news/bank-of-america-ai-gains-bny-goldman-sachs-wells-fargo/753264/) | BANK via press [R] |
| Goldman Sachs | US | GS AI Assistant; OneGS 3.0 | 2025-26 | ~40,000 of ~46,000 staff use weekly (TIME via search); no published savings | search summary | press [S] |
| Citi | US | Stylus Workspaces, Devin, Arc | 2026 | "~100,000 hours per week" capacity claim and 30-40% developer productivity target appear only on aggregators; not verified | [bankingnewsai Citi](https://www.bankingnewsai.com/banks/citigroup/ai-statistics) | AGGREGATOR, unverified [S] |
| Accenture (unnamed bank) | Global | AI scaled | 2025 | ~30% higher software engineering output | Accenture Top Trends 2026 | CONSULTANT [R] |

---

## Cautionary cases and red flags

| Case | What happened | Source | Label |
|------|---------------|--------|-------|
| **Klarna (2024 to 2025)** | Claimed AI did work of ~700 agents (Feb 2024; later >800). In May 2025 CEO told Bloomberg cost was weighted too heavily, quality was lower, and Klarna started hiring human agents so a human is always reachable. Klarna disputes the "reversal" label; headcount had fallen 22% to ~3,500 via attrition. | [Entrepreneur, 9 May 2025](https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396) | CEO statement [R] |
| **Commonwealth Bank (Jul to Aug 2025)** | Announced 45 customer-service job cuts, citing an AI voice bot reducing call volumes. Union said volumes rose and managers were taking calls. After a Fair Work dispute, CBA reversed on 21 Aug 2025, called it an "error", said it "did not adequately consider all relevant business considerations". CEO Comyn: full AI potential is "many years away". | [ABC News, 21 Aug 2025](https://www.abc.net.au/news/2025-08-21/cba-backtracks-on-ai-job-cuts-as-chatbot-lifts-call-volumes/105679492) | BANK statement + union claim [R] |
| **IDFC FIRST collections bots** | Even the bank's own FY26 number is 0.7x to 1.0x of human productivity in early buckets, not a clear win. | IDFC AR | BANK [R] |
| **JPMorgan measurement gap** | CEO says GenAI time savings are not counted in NPV or headcount; CDAO says gains are "mostly from traditional machine learning right now" (American Banker, Nov 2025). A search summary also reports a Q3 2026 comment that AI benefits are not yet visible in results because token costs offset productivity (unverified). | JPMC transcript; [American Banker](https://www.americanbanker.com/news/bank-of-america-jpmorganchase-execs-report-returns-on-ai) | BANK [R] / [S] |
| **McKinsey on realised value** | Most firms have used AI to lift individual productivity with negligible bottom-line effect so far. | search summary of GBAR 2026 | CONSULTANT [S] |
| **Chatbot misbehaviour** | Libra Internet Bank assistant "Lia" insulted a customer (17 Sep 2026, institution confirmed per tracker); Block support bots reportedly told customers to close accounts (unconfirmed). | [bankingnewsai incidents](https://www.bankingnewsai.com/ai-incidents/year/2026) | AGGREGATOR [S] |
| **Legal exposure** | Former regulators argue AI chatbots that give wrong info, block access to humans or leave complaints unresolved may already breach consumer-protection law; CFPB warned banks in 2023. As of Sep 2026 one source says no US bank fined specifically for GenAI misuse (unverified). | [CU Today](https://www.cutoday.info/Fresh-Today/Former-Regulators-Warn-AI-Customer-Service-Chatbots-May-Already-Be-Breaking-The-Law) | [S] |
| **Customer-directed agents** | Oct 2026: JPMorgan, Citi, Schwab, Wells Fargo moved to block or limit third-party AI agents logging into accounts; California regulator examining liability shifting. | [Biometric Update](https://www.biometricupdate.com/202612/banks-seek-to-shift-ai-agent-losses-to-consumers-as-regulators-question-authorization) | press [S] |
| **Voice UPI liability** | No NPCI dispute protocol for speech-recognition errors reported (single source). | [Clarity Times](https://claritytimes.org/voice-upi-payment-error-who-pays-for-bhashini-mistakes/) | [S] |
| **Vendor-number hygiene** | Nearly all Indian collections/activation percentages come from vendor pages with anonymous clients and no control group. | multiple | VENDOR |
| **AI collections backlash** | Searched specifically; no documented India backlash or regulator action against AI collection voice calls found. Absence of evidence, not evidence of absence. | n/a | n/a |

---

## Top-down benchmarks

| Source | Figure | Date | Notes | Link | Label |
|--------|--------|------|-------|------|-------|
| McKinsey (MGI) | GenAI could add $200B to $340B a year to global banking = **2.8% to 4.7% of industry revenue** (also expressed as 9% to 15% of operating profit), mostly productivity | 2023 | Still the headline. Potential, not measured | [McKinsey, Scaling gen AI in banking](https://www.mckinsey.com/industries/financial-services/our-insights/scaling-gen-ai-in-banking-choosing-the-best-operating-model) | CONSULTANT [S] |
| McKinsey Global Banking Annual Review 2026, "The AI disruption dividend" | AI could cut industry operating costs **15% to 20%** (competition may pass part to customers/non-banks); agents moving 5% to 10% of checking balances cut deposit profits ~20%; 2025 global net income +7% to $1.3T; 46,000-consumer survey: 74% of consumers using AI for banking use ChatGPT/Claude/Gemini vs 37% their bank's chatbot; 48% of exec rank data readiness top obstacle | Nov 2026 | Primary PDF timed out; figures via search summaries | [McKinsey GBAR](https://www.mckinsey.com/capabilities/tech-and-ai/our-insights/global-banking-annual-review) | CONSULTANT [S] |
| McKinsey (agentic) | Banks that do not reinvent could see ~$1.2T profit pools shrink by up to ~10% over 5-10 years | 2025 | via search summary | [McKinsey](https://www.mckinsey.com/industries/financial-services/our-insights/banking-matters/agentic-ai-will-shake-up-banking-shrinking-global-profit-pools) | [S] |
| BCG | Retail banks could unlock >**$370B** a year of extra profit by 2030 (~30% above BAU); agents = 17% of AI value in 2025, 29% by 2028; AI collections agents 30-40% lower cost; many incumbents cost-income 60%+ vs ~35% for digital banks | Nov 2025 | Retail banking only | [BCG press](https://www.bcg.com/press/5november2025-300-billion-profit-potential-retail-banks-via-ai); [BCG Branches to Bots](https://www.bcg.com/publications/2025/branches-to-bots-will-ai-transform-retail-banking) | CONSULTANT [R] |
| Accenture, Top Banking Trends 2026 | Top 200 banks scaling GenAI over 3 yrs: revenue +5%, opex -8%, loan-loss provisions -16% = ~$289B; ~1 in 4 leaders scaling AI report EBIT/profit uplift >5%; ~70% of IT spend goes to maintenance (run) | Dec 2025 | | [Accenture PDF](https://www.accenture.com/content/dam/accenture/final/industry/banking/document/Banking-Top-Trends-FY26-Report-Final.pdf) | CONSULTANT [R] |
| Accenture (earlier) | Up to 30% productivity from GenAI; only ~10% of APAC banks AI-ready | 2024-25 | | [DQ India](https://www.dqindia.com/data-and-ai/only-10-of-apac-banks-are-ai-ready-finds-accenture-report-9474133) | CONSULTANT [S] |
| Evident AI Index 2025 (Oct 2025) | 50 banks, 70+ metrics. Top 10: JPMorgan, Capital One, RBC, CommBank, Morgan Stanley, Wells Fargo, UBS, HSBC, Goldman, BofA. AI headcount >90,000 (+25%). Banks reporting total ROI doubled. JPM AI ROI "heading toward $2B"; RBC target up to C$1B by 2027. **No Indian banks in Index.** | Oct 2025 | | [Evident brief](https://evidentinsights.com/bankingbrief/heres-the-2025-evident-ai-index/) | CONSULTANT [R] |
| Evident AI Index 2026 (6 Oct 2026) | JPM #1 for 5th year, Capital One #2, RBC #3, CommBank #4, Wells #5 (inferred), UBS #6, Citi #8, TD #10, Lloyds #15, Westpac #36. Avg score +26% YoY (3x prior pace); banks reporting AI value 12 (from 8); >1,100 use cases. JPM recovered ~$2B AI dev spend; TD $137M gains YTD; RBC ~$700M target. DBS and Indian banks unranked in text | Oct 2026 | | [Evident, Inside the 2026 AI Index](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index) | CONSULTANT [R] |
| BCG-FICCI-IBA (FIBAC 2025) | 35-40% of low-value activities automatable at maturity; 66% of Indian consumers would trust AI banking for expense tracking and chat | 2025 | | [FICCI blog / BCG PDF](https://web-assets.bcg.com/18/16/418b2b20470385cc380a7bddc226/fibac-2025.pdf) | CONSULTANT [S] |
| BCG-FICCI-IBA (FIBAC 2026) | AI agents in credit: TAT -50% to -90%, >95% first-time-right, opex -40% to -60%, credit mortality -20% to -30%. GenAI use cases under implementation: 86% of banks in 2026 vs 44% in 2025 vs 10% in 2024 (adoption stat via secondary). Opex plus collection = 40-50% of the cost of serving credit | Aug 2026 | Projections | [Webindia123](https://news.webindia123.com/news/Articles/Business/20260812/4486337.html); [Outlook Business](https://www.outlookbusiness.com/industry/indian-banks-must-make-ai-core-strategy-as-credit-growth-productivity-risks-rise-ficci-iba-bcg-report); [The Kanal](https://thekanal.in/en-IN/details/indian-banks-embrace-genai-adoption-rises-from-10-to-86-in-two-years-17621) | CONSULTANT [R/S] |
| RBI FREE-AI Committee | 20.8% of regulated entities had AI in production (Aug 2025); 67% wanted to explore it; 26 recommendations, 7 sutras, 6 pillars | 13 Aug 2025 | | [RBI report](https://rbidocs.rbi.org.in/rdocs/PublicationReport/Pdfs/FREEAIR130820250A24FF2D4578453F824C72ED9F5D5851.PDF); India Fintech substack | REGULATOR [S] |
| RBI Deputy Governor Patra | GenAI to add $359B to $438B to India GDP by FY30 | Nov 2024 | economy-wide | [Business Standard](https://www.business-standard.com/amp/industry/banking/generative-ai-to-add-359-bn-438-bn-to-india-s-gdp-by-fy30-rbi-dg-patra-124111300732_1.html) | REGULATOR [S] |
| NASSCOM-EY AI Adoption Index | BFSI plus 3 sectors ~60% of ~$500B AI-driven value add for India by FY26; BFSI-specific ~$60B but year unclear. EY "AIdea of India": GenAI could add $1.2T to $1.5T to GDP | 2024-25 | Old and indirect | [EY-NASSCOM PDF](https://www.ey.com/content/dam/ey-unified-site/ey-com/en-in/insights/ai/documents/ey-nasscom-ai-adoption-index.pdf) | CONSULTANT [S] |
| Bajaj Finance long-range strategy | FY26 to FY30: ops/service cost -50%, productivity +12-15%, RoE 18.1% to 19-21%, risk analysis 10-15 days to 1 day | FY26 | A company target | India Fintech substack | BANK (target) [R] |

AI share of bank tech spend: **not found** from a primary source. Datapoints only: JPMorgan referred to ~$20B tech spend (analyst's framing on Feb 2026 call); BofA ~$13B IT budget with ~a quarter to new technology (CIO Dive, 2025); NatWest GBP 1.2bn tech/data/AI spend in 2025; Accenture says ~70% of bank IT spend is run/maintain. Gartner and IDC bank-specific AI-share figures were only on blogs and are excluded.

Adoption stats: BofA >90% of ~210,000 staff use AI; BBVA >100,000 users; Axis 84,000 users; HDFC 50,631 skilled; Evident 1,100+ use cases across 50 banks; RBI 20.8% of Indian REs in production (Aug 2025).

---

## Where the industry is heading, 2026 to 2028

1. **Copilots to agents.** BCG: agents were 17% of AI value in 2025, heading to 29% by 2028 ([BCG](https://www.bcg.com/publications/2025/branches-to-bots-will-ai-transform-retail-banking)). In production already: DBS Joy went agentic in Jul 2026 ([DBS](https://www.dbs.com/newsroom/DBS_Gen_AI_enabled_virtual_assistants_reach_10_million_customers_and_go_agentic)); HDFC is building an agentic trade platform and 15+ agents on Neev ([HDFC AR](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf)); Bajaj has 27 agents live and 600+ planned for FY27 (down from 800 per a MediaNama headline I could not open) ([India Fintech](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short)); TD's agentic mortgage tool saves 15 hrs per mortgage; Capital One MACAW reached call centres ([Evident 2026](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index)); SBI piloting an agent on YONO Business ([IBEF](https://www.ibef.org/news/sbi-uses-ai-to-underwrite-nearly-us-11-32-billion-in-msme-loans-in-fy26)).
2. **Voice as the primary interface in emerging markets.** HDFC, IDFC FIRST, Bajaj and Axis all describe multilingual voice bots in annual reports; Mahindra Finance + Sarvam passed 1 crore calls across 12 languages ([Sarvam](https://www.sarvam.ai/stories/mahindra-finance-voice-agents)); RBI and Digital India BHASHINI signed an MoU (23 Feb 2026) to build "Banking BHASHINI" for 22 languages, and PNB signed on 15 Jul 2026 ([Organiser](https://organiser.org/2026/07/30/372660/bharat/bhashini-pnb-pact-destined-to-take-multilingual-ai-powered-banking-to-every-indian/)); NPCI Hello! UPI brings voice to UPI; DBS plans voice agentic AI in Q4 2026. Caveat: outcome data for voice is still thin (see units 1 to 6).
3. **Sovereign / in-country models.** NPCI unveiled FiMI Banking on 10 Sep 2026, a compact sovereign model built on open Gemma, co-developed with HDFC Bank, with IndicBank Bench (799 test cases) and a 1,000-task agentic benchmark ([Retail Banker International](https://www.retailbankerinternational.com/news/india-npci-hdfc-sovereign-ai-retail-banking-model/); [arXiv 2609.03960](https://arxiv.org/abs/2609.03960)); Sarvam and IDFC FIRST announced a joint "self-improving bank" lab on 9 Sep 2026, with example KPIs of collections recovery, fraud catch and call deflection ([AlphaSignal](https://alphasignal.ai/news/sarvam-teams-up-with-idfc-first-bank-to-build-a-self-improving-ai-bank)); Gnani deploys on-prem in PSU banks; Itaú bought NeoSpace for foundation models and says unit token cost halved from 1Q25 to 3Q26 (secondary); China Merchants Bank cut inference cost >60% ([Evident 2026](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index)).
4. **AI-enabled fraud and deepfakes.** Deloitte projects US GenAI-enabled fraud losses of $40B by 2027 ([via Trusona](https://www.trusona.com/blog/deepfake-fraud-statistics-2026)); defence is also AI: CBA's agentic fraud agent, MuleHunter.AI in 26 to 29 Indian banks with an I4C data link from May 2026; banks are simultaneously restricting customer-directed AI agents ([Biometric Update](https://www.biometricupdate.com/202612/banks-seek-to-shift-ai-agent-losses-to-consumers-as-regulators-question-authorization)); McKinsey flags agents as a deposit-disintermediation risk.
5. **Regulation tightening.** RBI FREE-AI (13 Aug 2025) was followed by RBI's Guidance on Responsible Adoption of AI (10 Dec 2026): board-approved AI policy, risk appetite, senior owner, override/kill switch for autonomous systems, with model-risk guidance finalised 3 Dec 2026 and banks accountable for vendor AI ([Business Standard via search](https://www.business-standard.com/finance/news/rbi-seeks-board-approved-ai-policies-kill-switches-for-autonomous-agents-126121001227_1.html); [RMA India](https://rmaindia.org/rbi-raai-guidance-2026-what-has-changed-since-the-free-ai-committee-report/)) [S, newest and only partly corroborated]; recovery-conduct rules still bind AI callers. Elsewhere, US former regulators warn of chatbot liability; MAS final AI risk guideline status not confirmed.
6. **Operating model and headcount.** JPMorgan: ops headcount to trend down ~10% in 5 years while business grows 25%+, and Dimon says some units cut up to 30-40% and displaced staff were redeployed (July 2026, via search; headcount line in JPMC transcripts above); Bajaj IVR desk 91 to 30; Goldman OneGS 3.0 limits headcount growth; Standard Chartered and HSBC cuts reported (aggregator figures, unverified); DBS planned ~4,000 contract roles over 3 years (single source); BofA headcount ~300,000 to ~212,000 over 15 years. Reversals (CBA, Klarna) show the limit. Evident: AI headcount at the 50 banks >90,000.

---

## Evidence gaps to flag in the case study

- No bank-disclosed AI-attributed CASA/deposit, card activation, card spend or retention uplift.
- No bank-disclosed roll-rate or cure-rate change from AI collections; the one disclosed collections number is productivity parity (0.7x to 1.0x).
- No published containment or cost-per-contact before/after for Indian bank voice bots (Bajaj and DBS closest).
- No bank pilot results for vernacular voice onboarding of agri/KCC borrowers; PNB-BHASHINI and Mahindra Finance have scale but no outcome metrics.
- No volume data for NPCI Hello! UPI.
- Several primary sources could not be opened (McKinsey pages timed out; BofA, Wells Fargo, American Banker, OCBC Computer Weekly timed out or were blocked), so those rows are [S].
- Search-tool summaries are machine-written and sometimes disagreed on dates and figures; anything marked [S] should be re-checked against the linked source before use in a client-facing deck.

## Sources opened and read in full or in part (primary-weighted)

- [HDFC Bank Integrated Annual Report 2025-26](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf)
- [IDFC FIRST Bank Integrated Report 2025-26](https://www.idfcfirst.bank.in/content/dam/idfcfirstbank/pdf/annual-report/Integrated-Annual-Report-FY-2025-2026.pdf)
- [Axis Bank Integrated Annual Report 2025-26](https://www.axis.bank.in/docs/default-source/annual-reports/for-axis-bank/annual-report-for-the-year-2025-2026.pdf)
- [Kotak Mahindra Bank FY26 annual report](https://www.kotak.bank.in/content/dam/Kotak/investor-relation/Financial-Result/Annual-Reports/FY-2026/kotak-mahindra-bank/Kotak-Mahindra-Bank-Limited-FY26.pdf) (qualitative only: in-house Kotak AI platform, voice agents, conversational AI for frontline)
- [ICICI Bank Annual Report 2025-26](https://www.sec.gov/Archives/edgar/data/0001103838/000095010326011004/dp250272_ex9901.pdf)
- [JPMorgan 2025 Investor Day CCB](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/events/2025/jpmc-2025-investor-day/ccb.pdf); [JPMC Company Update Feb 2026](https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/events/2026/jpmc-company-update-2026/company-update-full-event-transcript.pdf); [Lake letter](https://www.jpmorganchase.com/ir/annual-report/2025/ar-ceo-letter-marianne-lake)
- [DBS newsroom 28 Jul 2026](https://www.dbs.com/newsroom/DBS_Gen_AI_enabled_virtual_assistants_reach_10_million_customers_and_go_agentic); [Welcome.AI on DBS S$1bn](https://www.welcome.ai/content/dbs-redesigns-banking-workflows-as-ai-value-reaches-sgd-1-billion)
- [NatWest Feb 2026](https://www.natwestgroup.com/news-and-insights/latest-stories/ai-and-data/2026/feb/being-a-trusted-partner-for-tomorrows-banking-through-technology.html); [Lloyds via Resultsense](https://www.resultsense.com/news/2026-01-30-lloyds-ceo-ai-reskilling-warning)
- [OpenAI BBVA](https://openai.com/index/bbva/); [OpenAI Morgan Stanley](https://openai.com/index/morgan-stanley/)
- [Evident 2025](https://evidentinsights.com/bankingbrief/heres-the-2025-evident-ai-index/); [Evident 2026](https://evidentinsights.com/bankingbrief/inside-the-2026-ai-index)
- [BCG AI-first banks](https://www.bcg.com/publications/2026/how-ai-first-banks-are-rewriting-the-rules-of-retail-banking); [BCG press Nov 2025](https://www.bcg.com/press/5november2025-300-billion-profit-potential-retail-banks-via-ai); [BCG Branches to bots](https://www.bcg.com/publications/2025/branches-to-bots-will-ai-transform-retail-banking); [Accenture Top Banking Trends](https://www.accenture.com/content/dam/accenture/final/industry/banking/document/Banking-Top-Trends-FY26-Report-Final.pdf)
- [MediaNama on Bajaj Q3 FY26](https://www.medianama.com/2026/02/223-bajaj-finance-800-ai-agents-lending-operations/); [India Fintech substack (Bajaj AR, Tata Capital call)](https://indiafintech.substack.com/p/sell-before-they-build-it-ais-short)
- [Sarvam x Mahindra Finance](https://www.sarvam.ai/stories/mahindra-finance-voice-agents); [Inc42 GFF 2026](https://inc42.com/buzz/gff-2026-fintech-ai-partnerships-take-the-centre-stage-on-day-2/); [AlphaSignal Sarvam-IDFC](https://alphasignal.ai/news/sarvam-teams-up-with-idfc-first-bank-to-build-a-self-improving-ai-bank)
- [Retail Banker International FiMI](https://www.retailbankerinternational.com/news/india-npci-hdfc-sovereign-ai-retail-banking-model/); [arXiv FiMI Banking](https://arxiv.org/abs/2609.03960); [Organiser PNB-BHASHINI](https://organiser.org/2026/07/30/372660/bharat/bhashini-pnb-pact-destined-to-take-multilingual-ai-powered-banking-to-every-indian/)
- [IBEF SBI MSME AI](https://www.ibef.org/news/sbi-uses-ai-to-underwrite-nearly-us-11-32-billion-in-msme-loans-in-fy26); [Business Today HDFC Neev](https://www.businesstoday.in/technology/artificial-intelligence/story/hdfc-bank-bets-big-on-ai-with-in-house-genai-platform-neev-plans-to-transform-customer-service-lending-and-operations-542375-2026-07-11)
- [Gnani banking page](https://www.gnani.ai/industries/banking-and-lending); [Google Cloud HSBC release](https://www.googlecloudpresscorner.com/2023-06-21-Google-Cloud-Launches-AI-Powered-Anti-Money-Laundering-Product-for-Financial-Institutions); [Fortune on Capital One](https://fortune.com/2025/12/15/agentic-artificial-intelligence-automation-capital-one/); [J.P. Morgan Insights](https://www.jpmorgan.com/insights/payments/security-trust/ai-payments-efficiency-fraud-reduction)
- [ABC News CBA](https://www.abc.net.au/news/2025-08-21/cba-backtracks-on-ai-job-cuts-as-chatbot-lifts-call-volumes/105679492); [Capital Brief CBA fraud](https://www.capitalbrief.com/briefing/commonwealth-bank-builds-new-ai-agent-to-combat-fraud-f660e73d-bd9f-4c77-9e46-bc45c619c9a1/); [Entrepreneur on Klarna](https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396); [CIO Dive BofA](https://www.ciodive.com/news/bank-of-america-ai-gains-bny-goldman-sachs-wells-fargo/753264/)
