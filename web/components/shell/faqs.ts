export type Faq = { id: string; question: string; answer: string };
export type FaqGroup = { title: string; items: Faq[] };

/**
 * Read-only answers shown in the sidebar. The card facts follow data/kb;
 * keep them in line with it and with the privacy page.
 */
export const FAQ_GROUPS: FaqGroup[] = [
  {
    title: "About Dhwani",
    items: [
      {
        id: "real-service",
        question: "Is this a real HDFC Bank service?",
        answer:
          "No. Dhwani is a concept prototype built for HDFC Bank. Card details come from public sources as of 2026-12-11 and may be out of date.",
      },
      {
        id: "which-cards",
        question: "Which cards can Dhwani talk about?",
        answer:
          "The ten most popular HDFC Bank credit cards: Regalia Gold, Millennia, MoneyBack+, Infinia, Diners Club Black, Tata Neu Infinity, IndianOil, Freedom, Swiggy Ornge and Pixel Play.",
      },
      {
        id: "languages",
        question: "Which languages work?",
        answer:
          "Hindi, Hinglish and English. Speak the way you normally do and Dhwani replies in kind.",
      },
      {
        id: "can-approve",
        question: "Can Dhwani approve my application?",
        answer:
          "No. It cannot approve a card, set a limit or decide eligibility. It can note your interest, book a callback or pass your request to a person.",
      },
      {
        id: "handoff",
        question: "What happens when Dhwani cannot help?",
        answer:
          "It passes the request on: an application, a callback, a limit review, a service request or a complaint. Nothing is sent to HDFC Bank from this prototype.",
      },
      {
        id: "caller-type",
        question: "What is the caller type button for?",
        answer:
          "It lets a tester call as a kind of customer, such as an online shopper or a student, so the demo starts with that person's record. Pick New visitor for a call with no record.",
      },
    ],
  },
  {
    title: "Privacy and safety",
    items: [
      {
        id: "recorded",
        question: "Is my call recorded?",
        answer:
          "Yes, for quality and training. Ask Dhwani to stop recording at any time and recording stops, and the audio buffered so far is deleted.",
      },
      {
        id: "never-share",
        question: "What should I never share on the call?",
        answer:
          "A card number, CVV, OTP, password, Aadhaar number or full PAN. Dhwani will never ask for them.",
      },
      {
        id: "why-number",
        question: "Why does Dhwani ask for my mobile number?",
        answer:
          "To recognise you the next time you call, and to book a callback if you ask for one. It is stored without being read out loud.",
      },
    ],
  },
  {
    title: "Applying",
    items: [
      {
        id: "where-apply",
        question: "Where can I apply for a card?",
        answer:
          "On the HDFC Bank website, in NetBanking if you are already a customer, or at a branch. Pixel Play and Diners Club Black can also be applied for in the PayZapp app. Infinia is by invitation only.",
      },
      {
        id: "documents",
        question: "Which documents are needed?",
        answer:
          "The card pages name identity proof, address proof and income proof, such as salary slips or income-tax returns. An existing customer is not asked for identity again.",
      },
      {
        id: "eligible-approved",
        question: "Does being eligible mean I get the card?",
        answer:
          "No. You may be eligible, but final approval depends on the bank's own assessment. An application is not an approval.",
      },
      {
        id: "second-card",
        question: "Can I get a second HDFC card?",
        answer:
          "Dhwani does not offer a second HDFC Bank credit card to someone who already holds one. An upgrade needs your explicit consent.",
      },
      {
        id: "pixel-deposit",
        question: "How does the Pixel Play deposit-backed card work?",
        answer:
          "It is applied for only in the PayZapp app, with a limit of up to 90% of the deposit. The page says no credit score or income proof is needed, but the bank still reviews the application. Minimum deposit and tenure are confirmed by a specialist.",
      },
    ],
  },
  {
    title: "Fees and charges",
    items: [
      {
        id: "annual-fees",
        question: "What are the annual fees?",
        answer:
          "Joining and annual fee are the same amount on each card: MoneyBack+ ₹500, Swiggy Ornge ₹500, Millennia ₹1,000, Regalia Gold ₹2,500 and Infinia ₹12,500. Ask Dhwani about any other card.",
      },
      {
        id: "fee-waiver",
        question: "Can the renewal fee be waived?",
        answer:
          "On several cards, yes, if you spend enough in a year: ₹50,000 on MoneyBack+, ₹1,00,000 on Millennia, ₹1,50,000 on Swiggy Ornge and ₹4,00,000 on Regalia Gold.",
      },
      {
        id: "infinia-fees",
        question: "Are Infinia's late and cash advance fees published?",
        answer:
          "No. The bank's table leaves out the Infinia metal edition, so a specialist confirms those figures. Dhwani will not guess them.",
      },
    ],
  },
  {
    title: "Bills and interest",
    items: [
      {
        id: "statement",
        question: "How often do I get a statement?",
        answer:
          "Monthly, by post or email as you choose. The billing date can be changed through the bank.",
      },
      {
        id: "interest",
        question: "What interest do I pay if I don't clear the bill?",
        answer:
          "3.75% a month (45% a year) on most cards, and 1.99% a month (23.88% a year) on the two metal cards.",
      },
      {
        id: "interest-free",
        question: "How long is the interest-free period?",
        answer:
          "Up to 50 days on these cards, but only if the previous balance is paid in full and there is no cash advance.",
      },
      {
        id: "how-pay",
        question: "How can I pay the bill?",
        answer:
          "PayZapp, mobile banking, NetBanking, an ATM, a standing instruction, NEFT, RTGS, IMPS, BillDesk, a cheque or cash at a branch. Never read out a full card number.",
      },
      {
        id: "minimum-due",
        question: "What is the minimum amount due?",
        answer:
          "It is printed on your statement. Paying only the minimum leaves a balance that attracts interest.",
      },
      {
        id: "dispute",
        question: "How long do I have to dispute a charge?",
        answer:
          "30 days from the statement date, in writing. After that the statement is treated as accepted.",
      },
    ],
  },
  {
    title: "Limits and score",
    items: [
      {
        id: "who-limit",
        question: "Who decides my credit limit?",
        answer:
          "HDFC Bank does. Dhwani never promises a limit. A higher income or a stronger history can lead to a higher one.",
      },
      {
        id: "cash-limit",
        question: "How much cash can I withdraw?",
        answer:
          "Up to 40% of your credit limit. Cash advances are priced separately from purchases.",
      },
      {
        id: "overlimit",
        question: "What if I go over my limit?",
        answer:
          "Going over needs your explicit consent. The stored charge is 2.5% of the over-limit amount, with a minimum of ₹550.",
      },
      {
        id: "min-score",
        question: "Is there a minimum credit score?",
        answer:
          "Most cards do not publish one. MoneyBack+ says a score above 650 is typically recommended but can vary. A specialist confirms the rest.",
      },
    ],
  },
  {
    title: "Rewards and closing",
    items: [
      {
        id: "points-expiry",
        question: "Do reward points expire?",
        answer:
          "On MoneyBack+, Millennia, IndianOil and Pixel Play, unredeemed points lapse after 2 years. Tata Neu NeuCoins must be claimed in the Tata Neu app within 12 months.",
      },
      {
        id: "close-card",
        question: "How do I close a card?",
        answer:
          "Ask HDFC Bank to close it, pay what is due and redeem your points first. A specialist confirms whether any charge applies.",
      },
    ],
  },
];

export const FAQS: Faq[] = FAQ_GROUPS.flatMap((group) => group.items);
