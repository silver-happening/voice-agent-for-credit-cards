export type Faq = {
  id: string;
  /** The chunk_id of the entry in data/kb/faq that Dhwani answers this from. */
  source: string;
  /**
   * First 12 hex digits of the SHA-256 of that entry with its whitespace
   * collapsed. tests/faqs.test.ts fails when the entry changes, so a rewrite
   * here is read again against the new text before the hash is updated.
   */
  sourceHash: string;
  question: string;
  answer: string;
};
export type FaqGroup = { title: string; items: Faq[] };

/**
 * Read-only answers shown in the sidebar. Each one is a customer-facing
 * version of an entry in data/kb/faq, the same knowledge Dhwani searches
 * during a call. tests/faqs.test.ts fails if a source entry goes missing or
 * an amount here no longer appears in it.
 */
export const FAQ_GROUPS: FaqGroup[] = [
  {
    title: "Applying",
    items: [
      {
        id: "where-apply",
        source: "faq-apply-channels",
        sourceHash: "8061e852c5b9",
        question: "Where can I apply for a card?",
        answer:
          "On the HDFC Bank website, in NetBanking if you are already a customer, or at a branch. Pixel Play and Diners Club Black can also be applied for in the PayZapp app. Infinia is by invitation only. Dhwani itself does not submit an application.",
      },
      {
        id: "documents",
        source: "faq-apply-documents",
        sourceHash: "e940b8234bca",
        question: "Which documents do I need?",
        answer:
          "The card pages name identity proof, address proof and income proof, such as salary slips or income-tax returns. An existing customer is not asked for identity and address again when they are already on record.",
      },
      {
        id: "approval-time",
        source: "faq-apply-no-timeline",
        sourceHash: "92794b018699",
        question: "How many days does approval take?",
        answer:
          "The card pages do not promise a fixed number of days. A specialist confirms the current timeline.",
      },
      {
        id: "eligible-approved",
        source: "faq-not-an-approval",
        sourceHash: "4a5892642c96",
        question: "Does being eligible mean the card is approved?",
        answer:
          "No. You may be eligible, but final approval depends on the bank's own assessment and on your explicit consent. Dhwani cannot approve a card.",
      },
      {
        id: "min-score",
        source: "faq-score-varies",
        sourceHash: "5c58df8b133b",
        question: "Is there a minimum credit score?",
        answer:
          "Most cards do not publish one. The MoneyBack+ page says a score typically above 650 is recommended but that the requirement can vary. Millennia follows the bank's internal policy. A specialist confirms the rest.",
      },
      {
        id: "second-card",
        source: "faq-apply-second-card",
        sourceHash: "60a3ac17406f",
        question: "Can I get a second HDFC credit card?",
        answer:
          "No. Someone who already holds an HDFC Bank credit card is not offered a second one. An upgrade needs your explicit consent.",
      },
    ],
  },
  {
    title: "Fees and charges",
    items: [
      {
        id: "millennia-fee",
        source: "faq-millennia-annual",
        sourceHash: "45f7d316c877",
        question: "What is the Millennia annual fee?",
        answer:
          "The joining fee and the annual fee are ₹1,000 each. Spend ₹1,00,000 in a year and the renewal fee can be waived.",
      },
      {
        id: "regalia-fee",
        source: "faq-regalia-annual",
        sourceHash: "8df8f267469f",
        question: "What is the Regalia Gold annual fee?",
        answer:
          "The joining fee and the annual fee are ₹2,500 each. Spend ₹4,00,000 in a year and the renewal fee can be waived.",
      },
      {
        id: "late-fee",
        source: "faq-late-payment",
        sourceHash: "331abf313303",
        question: "What are the late payment fees?",
        answer:
          "On every card except the invitation-only metal card, the fee depends on the amount due: ₹0 up to ₹100, ₹100 up to ₹500, ₹500 up to ₹1,000, ₹600 up to ₹5,000, ₹750 up to ₹10,000, ₹900 up to ₹25,000, ₹1,100 up to ₹50,000, and ₹1,300 above that.",
      },
      {
        id: "cash-advance",
        source: "faq-cash-advance",
        sourceHash: "3ae01890627d",
        question: "What does a cash advance cost?",
        answer:
          "2.5% of the amount or ₹500, whichever is higher, plus finance charges from the withdrawal date until it is paid in full. There is no interest-free period on a cash advance.",
      },
    ],
  },
  {
    title: "Bills, interest and limits",
    items: [
      {
        id: "interest",
        source: "faq-revolving-interest",
        sourceHash: "f97c39f2a44f",
        question: "What interest do I pay if I don't clear the bill?",
        answer:
          "On MoneyBack+, Millennia, Regalia Gold, Tata Neu Infinity, IndianOil, Freedom, Swiggy Ornge and Pixel Play it is 3.75% a month (45% a year). Infinia and Diners Club Black have a lower rate, which Dhwani can tell you.",
      },
      {
        id: "interest-free",
        source: "faq-grace-period",
        sourceHash: "0357ceda7d44",
        question: "When is there an interest-free period?",
        answer:
          "Up to 50 days, when the previous bill is paid in full and there is no cash advance. It is not available if a balance was carried or cash was withdrawn.",
      },
      {
        id: "how-pay",
        source: "faq-how-to-pay",
        sourceHash: "8a1dd191052c",
        question: "How can I pay the bill?",
        answer:
          "PayZapp, mobile banking, NetBanking, an ATM, a standing instruction on an HDFC Bank account, NEFT, RTGS, IMPS, BillDesk, a cheque, or cash at a branch. Never read out a full card number.",
      },
      {
        id: "minimum-due",
        source: "faq-minimum-due",
        sourceHash: "ef093f37e707",
        question: "What is the minimum amount due?",
        answer:
          "It is printed on your statement. Paying only the minimum leaves a balance that can attract interest.",
      },
      {
        id: "who-limit",
        source: "faq-limit-bank-decides",
        sourceHash: "f69eeb5733c0",
        question: "Who decides my credit limit?",
        answer:
          "HDFC Bank does. Dhwani never promises a limit. A higher income or a stronger history can lead to a higher one.",
      },
    ],
  },
  {
    title: "Rewards and travel",
    items: [
      {
        id: "millennia-cashback",
        source: "faq-millennia-online-rewards",
        sourceHash: "8cc8e78ffbc5",
        question: "How much cashback does Millennia give online?",
        answer:
          "5% cashback on the listed online partners, such as Amazon, Flipkart, Myntra, Swiggy and Zomato, capped at ₹1,000 a month.",
      },
      {
        id: "points-expiry",
        source: "faq-reward-expiry",
        sourceHash: "0949c6483f77",
        question: "Do reward points expire?",
        answer:
          "On MoneyBack+, Millennia, IndianOil and Pixel Play, unredeemed points lapse after 2 years. Tata Neu NeuCoins must be claimed within 12 months. Swiggy Ornge cashback is credited against your outstanding amount, so it does not expire.",
      },
      {
        id: "lounge",
        source: "faq-lounge-unlimited",
        sourceHash: "355dc0a69379",
        question: "Which cards give unlimited lounge access?",
        answer:
          "Infinia and Diners Club Black, for the primary and add-on cardholder. Infinia names Priority Pass for international lounges, and Diners Club Black lists 1300 or more lounges.",
      },
    ],
  },
  {
    title: "Safety",
    items: [
      {
        id: "lost-card",
        source: "faq-lost-card",
        sourceHash: "1ecdf0973730",
        question: "What should I do if my card is lost?",
        answer:
          "Block it straight away through MyCards, NetBanking or the phone numbers on the HDFC Bank credit card pages. Replacing a non-metal card costs ₹199.",
      },
      {
        id: "never-otp",
        source: "faq-never-otp",
        sourceHash: "422ac22df8b2",
        question: "Should I ever share an OTP?",
        answer:
          "No. Dhwani never asks for a PAN, Aadhaar, full card number, CVV or OTP, and the bank will not ask for your OTP either.",
      },
    ],
  },
];

export const FAQS: Faq[] = FAQ_GROUPS.flatMap((group) => group.items);

/**
 * Every entry in data/kb/faq that the sidebar does not show, and why.
 * agent_rule: an instruction to Dhwani, not an answer for a customer.
 * not_added_yet: a customer answer Dhwani knows that has no sidebar rewrite.
 * tests/faqs.test.ts fails when a new entry is in neither this list nor the
 * sidebar, so the two lists cannot drift apart without someone choosing.
 */
export const HIDDEN_FAQ_SOURCES: Record<
  string,
  "agent_rule" | "not_added_yet"
> = {
  "faq-apply-no-secrets": "agent_rule",
  "faq-apply-pixel-fd": "not_added_yet",
  "faq-statement": "not_added_yet",
  "faq-pay-full": "not_added_yet",
  "faq-billing-disputes": "not_added_yet",
  "faq-close-request": "not_added_yet",
  "faq-points-expiry": "not_added_yet",
  "faq-close-no-second-card": "agent_rule",
  "faq-limit-deposit-backed": "not_added_yet",
  "faq-cash-limit": "not_added_yet",
  "faq-overlimit-consent": "not_added_yet",
  "faq-limit-no-number": "agent_rule",
  "faq-score-not-guaranteed": "not_added_yet",
  "faq-score-pay-on-time": "not_added_yet",
  "faq-service-not-a-sale": "agent_rule",
  "faq-moneyback-age": "not_added_yet",
  "faq-moneyback-income": "not_added_yet",
  "faq-millennia-age": "not_added_yet",
  "faq-millennia-income": "not_added_yet",
  "faq-regalia-eligibility": "not_added_yet",
  "faq-moneyback-annual": "not_added_yet",
  "faq-ornge-annual": "not_added_yet",
  "faq-infinia-fees-unpublished": "not_added_yet",
  "faq-replacement": "not_added_yet",
  "faq-overlimit": "not_added_yet",
  "faq-replacement-metal": "not_added_yet",
  "faq-metal-interest": "not_added_yet",
  "faq-cash-advance-interest": "not_added_yet",
  "faq-emi-not-one-rate": "not_added_yet",
  "faq-regalia-forex": "not_added_yet",
  "faq-forex-unpublished": "not_added_yet",
  "faq-forex-published": "not_added_yet",
  "faq-regalia-lounge": "not_added_yet",
  "faq-millennia-lounge": "not_added_yet",
  "faq-moneyback-lounge": "not_added_yet",
  "faq-ornge-golf": "not_added_yet",
  "faq-millennia-other-rewards": "not_added_yet",
  "faq-ornge-rewards": "not_added_yet",
  "faq-moneyback-rewards": "not_added_yet",
  "faq-regalia-rewards": "not_added_yet",
  "faq-ornge-min-transaction": "not_added_yet",
  "faq-contactless": "not_added_yet",
  "faq-block-card": "not_added_yet",
  "faq-zero-liability": "not_added_yet",
};
