# Catalog sources

Fetched 11 December 2026. Every fee, rate, reward, and eligibility figure in `cards.json` comes from the pages below. If a public page did not state one number, the field is null and `note` says so.

Prototype line used in the catalog and in `compliance.yaml`:

> Concept prototype built for HDFC Bank — not a live HDFC service. Product details are from public sources as of 2026-12-11.

This is not a live HDFC Bank service.

## Shared schedule

Most Important Terms and Conditions, personal cards, dated November 2026, version 4.21 (one line in the PDF also says updated 07 December 2026):

https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/personal-banking/discover-products/cards/credit-cards/personal-mitc/mitc-in-english.pdf

Taken from that PDF for the five cards, except where a product page is more specific:

- Revolving interest for variants other than the Infinia and Diners metal group: 3.75% a month, 45% a year. Stored on MoneyBack+, Millennia, Regalia Gold, and the Swiggy HDFC Bank Credit Card. Not stored on the fixed-deposit card, because the same PDF says a card issued against a fixed deposit carries the rate of the variant.
- Late payment fees by total amount due: up to ₹100 nil; ₹101–₹500 ₹100; ₹501–₹1,000 ₹500; ₹1,001–₹5,000 ₹600; ₹5,001–₹10,000 ₹750; ₹10,001–₹25,000 ₹900; ₹25,001–₹50,000 ₹1,100; above ₹50,000 ₹1,300. Excluding Infinia.
- Cash advance: 2.5% or ₹500, whichever is higher, excluding Infinia metal.
- Over-limit: 2.5% of the over-limit amount, minimum ₹550, with explicit consent. The catalog stores the ₹550 minimum. The 2.5% is the same figure as the cash-advance percent.
- Replacement of a non-metal card: ₹199.
- Cash withdrawal limit: 40% of the credit limit.
- Interest-free period can run up to 50 days when the previous bill is paid in full and there is no cash advance.
- Contactless payments without a PIN: up to ₹5,000, also stated on the product pages.
- Dynamic currency conversion markup of 1.75% from 15 May 2026 on rupee transactions at an international location. This disagrees with the Swiggy fees FAQ, so Swiggy `forex_markup_pct` is null. See that card below.

Fee-waiver pricing MID for December 2026:

https://www.hdfc.bank.in/credit-cards/services/fee-waiver-condition

Used as a cross-check for MoneyBack+ (₹500, renewal spend ₹50,000), Millennia (₹1,000, renewal spend ₹1,00,000), and Regalia Gold (₹2,500, renewal spend ₹4,00,000).

Card index, to confirm the products were still listed:

https://www.hdfc.bank.in/credit-cards

## HDFC Bank MoneyBack+ Credit Card (`hdfc-moneyback-plus`)

- https://www.hdfc.bank.in/credit-cards/moneyback-plus-credit-card
- https://www.hdfc.bank.in/credit-cards/moneyback-plus-credit-card/fees-and-charges

Joining and renewal ₹500 plus taxes. Renewal waiver after ₹50,000 in a year. 10X CashPoints, described as up to 2.5% valueback, on Amazon, Flipkart, Swiggy, Reliance Smart SuperStore, and BigBasket, stored as 10 points per ₹100. Other spends: 2 CashPoints per ₹200, stored as 1 point per ₹100. Salaried age 21–60, net monthly income above ₹20,000 (stored as ₹2,40,000 a year). Self-employed age 21–65, ITR above ₹6,00,000. The record stores the wider maximum age, 65. The page FAQ says a score typically above 650 is recommended and that the requirement can vary, so `min_credit_score` is not stored. Forex markup is not stated on the product page and was not unambiguous in the MITC extract, so it is null. The product page does not name one network.

## HDFC Bank Millennia Credit Card (`hdfc-millennia`)

- https://www.hdfc.bank.in/credit-cards/millennia-credit-card
- https://www.hdfc.bank.in/credit-cards/millennia-credit-card/fees-and-charges
- https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/personal-banking/discover-products/cards/credit-cards/millennia-credit-card/Terms-and-Conditions-Millennia-Credit-Card.pdf (published 27 February 2026)

Joining and renewal ₹1,000 plus taxes. Renewal waiver after ₹1,00,000 in a year. 5% CashPoints on the named online partners, cap 1,000 a month, and 1% on other eligible spends, cap 1,000 a month. Statement redemption at ₹1 per point. Quarterly milestone: ₹1,000 voucher or 1 domestic lounge visit after ₹1,00,000 in a quarter. Stored lounge access is 4 domestic visits a year and 0 international, because the visit is optional against the voucher. The product page lists age 21–40 on both the salaried block and the following ITR block, salaried net monthly income above ₹35,000 (stored as ₹4,20,000 a year), and ITR above ₹6,00,000. Forex markup is not on the product page and was not unambiguous in the November 2026 MITC extract, so it is null. The product page says the minimum score follows internal policy, so `min_credit_score` is not stored. The product page does not name one network.

## HDFC Bank Regalia Gold Credit Card (`hdfc-regalia-gold`)

- https://www.hdfc.bank.in/credit-cards/regalia-gold-credit-card
- https://www.hdfc.bank.in/credit-cards/regalia-gold-credit-card/fees-and-charges

Joining and renewal ₹2,500 plus taxes. Renewal waiver after ₹4,00,000 of retail spend in 12 billing cycles. Foreign currency markup 2%, stated on the product page. Retail rewards: 5 points per ₹200, stored as 2.5 points per ₹100. Lounge: 3 domestic visits per calendar quarter after ₹60,000 spend in the preceding quarter, and 6 international visits a year on Priority Pass. Stored as 12 domestic and 6 international a year. Salaried age 21–60. Government net monthly income above ₹1,00,000. Non-government net monthly income above ₹1,50,000. Self-employed age 21–65, ITR above ₹18,00,000. The record stores maximum age 65 and minimum income ₹18,00,000 a year. The fees page says a lost-card reissue charge of ₹100. The November 2026 MITC says ₹199 for non-metal cards. This record uses the MITC figure. Catalogue redemption on the fees page is ₹99 per request. The product page does not name one network.

## Swiggy HDFC Bank Credit Card (`hdfc-swiggy`)

- https://www.hdfc.bank.in/credit-cards/swiggy-hdfc-bank-credit-card
- https://www.hdfc.bank.in/credit-cards/swiggy-hdfc-bank-credit-card/fees-and-charges
- https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/personal-banking/discover-products/cards/credit-cards/swiggy-hdfc-bank-credit-card/pdf/Terms-and-Conditions-Swiggy-HDFC-Bank-Credit-Card.pdf (published 19 June 2024)

The product page says HDFC has started moving existing holders to Swiggy Ornge or Swiggy BLCK, and that current-card benefits continue until that happens. The card is still on its own page and in the November 2026 MITC (joining ₹500, renewal waiver after ₹2,00,000). Those are the figures stored here. The card index also lists Swiggy Ornge and Swiggy BLCK as separate products. This row is not those cards.

Cashback from the product page and the terms PDF: 10% on the Swiggy app, cap ₹1,500 a billing cycle; 5% on listed online spends, cap ₹1,500; 1% on other eligible spends, cap ₹500. No cashback below ₹100. Welcome benefit: 3 months of Swiggy One if activated within 30 days. Golf: 12 lessons a year and 4 complimentary rounds. The page does not state airport lounge access. Salaried age 21–60, monthly income ₹15,000 and above (stored as ₹1,80,000 a year). Self-employed age 21–65, ITR above ₹6,00,000. The record stores maximum age 65.

Forex is null on purpose. The fees FAQ calls the dynamic currency conversion markup 3.5%. The November 2026 MITC states 1.75% from 15 May 2026 for the DCC case described there. Those official pages do not agree, so no forex percent is stored and none should be spoken.

The product page does not name one network.

## HDFC Bank Credit Card against Fixed Deposit (`hdfc-fd`)

- https://www.hdfc.bank.in/credit-cards/credit-card-against-fd

Indian citizen, age 18–75, HDFC Bank fixed deposit of at least ₹15,000, tenure at least one year. Credit limit 90% of the deposit. The page says income proof is not required. It also says the bank reviews the application and issues the card if eligibility is met. The headline says "instant approval". This catalog does not treat that headline as a guarantee.

Joining fee, annual fee, rewards, forex, and revolving interest are not one number on that page, because they follow the variant. Those fields are null. Late payment, cash advance, over-limit, and replacement use the shared MITC schedule above, with a note that interest still follows the variant. The page says the pledged deposit cannot be withdrawn directly. The page does not name one network. Employment types are not listed, so the record does not pretend the page named them; it allows the employment types the rest of the prototype can send, and marks `requires_fd`.

## Not used as a fee source

Third-party write-ups were not used for any number in `cards.json`. Where two HDFC pages disagreed, the field was left null instead of picking one.
