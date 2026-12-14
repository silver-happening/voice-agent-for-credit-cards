export type Faq = {
  id: string;
  /** The chunk_id of the entry in data/kb/faq that Dhwani answers this from. */
  source: string;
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
        question: "Where can I apply for a card?",
        answer:
          "On the HDFC Bank website, in NetBanking if you are already a customer, or at a branch. Pixel Play and Diners Club Black can also be applied for in the PayZapp app. Infinia is by invitation only. Dhwani itself does not submit an application.",
      },
      {
        id: "documents",
        source: "faq-apply-documents",
        question: "Which documents do I need?",
        answer:
          "The card pages name identity proof, address proof and income proof, such as salary slips or income-tax returns. An existing customer is not asked for identity and address again when they are already on record.",
      },
      {
        id: "approval-time",
        source: "faq-apply-no-timeline",
        question: "How many days does approval take?",
        answer:
          "The card pages do not promise a fixed number of days. A specialist confirms the current timeline.",
      },
      {
        id: "eligible-approved",
        source: "faq-not-an-approval",
        question: "Does being eligible mean the card is approved?",
        answer:
          "No. You may be eligible, but final approval depends on the bank's own assessment and on your explicit consent. Dhwani cannot approve a card.",
      },
      {
        id: "min-score",
        source: "faq-score-varies",
        question: "Is there a minimum credit score?",
        answer:
          "Most cards do not publish one. The MoneyBack+ page says a score typically above 650 is recommended but that the requirement can vary. Millennia follows the bank's internal policy. A specialist confirms the rest.",
      },
      {
        id: "second-card",
        source: "faq-apply-second-card",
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
        question: "What is the Millennia annual fee?",
        answer:
          "The joining fee and the annual fee are ₹1,000 each. Spend ₹1,00,000 in a year and the renewal fee can be waived.",
      },
      {
        id: "regalia-fee",
        source: "faq-regalia-annual",
        question: "What is the Regalia Gold annual fee?",
        answer:
          "The joining fee and the annual fee are ₹2,500 each. Spend ₹4,00,000 in a year and the renewal fee can be waived.",
      },
      {
        id: "late-fee",
        source: "faq-late-payment",
        question: "What are the late payment fees?",
        answer:
          "On every card except the invitation-only metal card, the fee depends on the amount due: ₹0 up to ₹100, ₹100 up to ₹500, ₹500 up to ₹1,000, ₹600 up to ₹5,000, ₹750 up to ₹10,000, ₹900 up to ₹25,000, ₹1,100 up to ₹50,000, and ₹1,300 above that.",
      },
      {
        id: "cash-advance",
        source: "faq-cash-advance",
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
        question: "What interest do I pay if I don't clear the bill?",
        answer:
          "On MoneyBack+, Millennia, Regalia Gold, Tata Neu Infinity, IndianOil, Freedom, Swiggy Ornge and Pixel Play it is 3.75% a month (45% a year). Infinia and Diners Club Black have a lower rate, which Dhwani can tell you.",
      },
      {
        id: "interest-free",
        source: "faq-grace-period",
        question: "When is there an interest-free period?",
        answer:
          "Up to 50 days, when the previous bill is paid in full and there is no cash advance. It is not available if a balance was carried or cash was withdrawn.",
      },
      {
        id: "how-pay",
        source: "faq-how-to-pay",
        question: "How can I pay the bill?",
        answer:
          "PayZapp, mobile banking, NetBanking, an ATM, a standing instruction on an HDFC Bank account, NEFT, RTGS, IMPS, BillDesk, a cheque, or cash at a branch. Never read out a full card number.",
      },
      {
        id: "minimum-due",
        source: "faq-minimum-due",
        question: "What is the minimum amount due?",
        answer:
          "It is printed on your statement. Paying only the minimum leaves a balance that can attract interest.",
      },
      {
        id: "who-limit",
        source: "faq-limit-bank-decides",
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
        question: "How much cashback does Millennia give online?",
        answer:
          "5% cashback on the listed online partners, such as Amazon, Flipkart, Myntra, Swiggy and Zomato, capped at ₹1,000 a month.",
      },
      {
        id: "points-expiry",
        source: "faq-reward-expiry",
        question: "Do reward points expire?",
        answer:
          "On MoneyBack+, Millennia, IndianOil and Pixel Play, unredeemed points lapse after 2 years. Tata Neu NeuCoins must be claimed within 12 months. Swiggy Ornge cashback is credited against your outstanding amount, so it does not expire.",
      },
      {
        id: "lounge",
        source: "faq-lounge-unlimited",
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
        question: "What should I do if my card is lost?",
        answer:
          "Block it straight away through MyCards, NetBanking or the phone numbers on the HDFC Bank credit card pages. Replacing a non-metal card costs ₹199.",
      },
      {
        id: "never-otp",
        source: "faq-never-otp",
        question: "Should I ever share an OTP?",
        answer:
          "No. Dhwani never asks for a PAN, Aadhaar, full card number, CVV or OTP, and the bank will not ask for your OTP either.",
      },
    ],
  },
];

export const FAQS: Faq[] = FAQ_GROUPS.flatMap((group) => group.items);
