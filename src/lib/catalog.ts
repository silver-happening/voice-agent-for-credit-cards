import type { CardId, CardSummary } from "./types";

export type Card = CardSummary & {
  annualFeeUsd: number;
  lateFee: string;
  bestFor: string;
};

const LATE = "up to $30, or up to $41 if another payment was late in the prior six billing cycles";

export const CARDS: Record<CardId, Card> = {
  everyday: {
    id: "everyday",
    name: "Halcyon Everyday",
    tagline: "Flat cash back, no annual fee",
    annualFee: "$0",
    annualFeeUsd: 0,
    rewards: "2 percent cash back on every purchase, paid as a statement credit once it reaches $25",
    apr: "a variable 18.99 to 27.99 percent",
    intro:
      "0 percent introductory APR on purchases and balance transfers for 12 months. The balance-transfer fee is 3 percent, or $5, whichever is greater.",
    credit: "Meant for fair, good, or excellent credit.",
    ftf: "3 percent",
    perks: "A straightforward cash-back card with no annual fee.",
    lateFee: LATE,
    bestFor: "groceries, gas, and everyday spend when you want no annual fee",
  },
  roam: {
    id: "roam",
    name: "Halcyon Roam",
    tagline: "Miles on travel and dining",
    annualFee: "$0 in the first year, then $95",
    annualFeeUsd: 95,
    rewards:
      "3 miles per dollar on travel and dining, and 1 mile per dollar on everything else. Miles are worth 1 cent each toward travel purchases",
    apr: "a variable 19.99 to 28.49 percent",
    intro: "No introductory APR on purchases. Balance transfers are 0 percent for 12 months, with a 5 percent fee.",
    credit: "Meant for good or excellent credit.",
    ftf: "none",
    perks: "No foreign transaction fee. Sample trip-delay benefit up to $300 if a common-carrier delay passes 12 hours.",
    lateFee: LATE,
    bestFor: "travel and dining a few times a year",
  },
  reserve: {
    id: "reserve",
    name: "Halcyon Reserve",
    tagline: "Flights, lounges, and a travel credit",
    annualFee: "$550",
    annualFeeUsd: 550,
    rewards:
      "4 miles per dollar on flights booked with the airline, 3 miles per dollar on hotels and dining, and 1 mile per dollar otherwise",
    apr: "a variable 20.99 to 28.99 percent",
    intro: "No introductory APR.",
    credit: "Meant for excellent credit.",
    ftf: "none",
    perks: "Up to $300 a year in statement credits for airline purchases, and a lounge-visit program for the primary cardholder.",
    lateFee: LATE,
    bestFor: "frequent flyers who will use the airline credit and lounge visits",
  },
  path: {
    id: "path",
    name: "Halcyon Path",
    tagline: "A first card for thin credit",
    annualFee: "$0",
    annualFeeUsd: 0,
    rewards: "1 percent cash back on purchases",
    apr: "a variable 22.99 to 28.99 percent",
    intro: "No introductory APR.",
    credit: "Meant for limited or building credit, including students.",
    ftf: "3 percent",
    perks: "Reports activity so a new credit history can grow. The starting limit is often lower, and it is not guaranteed.",
    lateFee: LATE,
    bestFor: "a first card or a thin credit file",
  },
  ledger: {
    id: "ledger",
    name: "Halcyon Ledger",
    tagline: "Cash back on business spend",
    annualFee: "$0 in the first year, then $125",
    annualFeeUsd: 125,
    rewards: "3 percent cash back on advertising, shipping, and office supplies, and 1 percent on other purchases",
    apr: "a variable 18.99 to 26.99 percent",
    intro: "No introductory APR.",
    credit: "Meant for a self-employed person or a small business. Personal credit is part of the review.",
    ftf: "none",
    perks: "Up to 5 employee cards at no extra fee in this sample.",
    lateFee: LATE,
    bestFor: "advertising, shipping, and office spend",
  },
};

export const CARD_IDS = Object.keys(CARDS) as CardId[];

export function cardById(id: string | null | undefined): Card | null {
  if (!id) return null;
  return CARDS[id as CardId] ?? null;
}

export function toSummary(card: Card): CardSummary {
  return {
    id: card.id,
    name: card.name,
    tagline: card.tagline,
    annualFee: card.annualFee,
    rewards: card.rewards,
    apr: card.apr,
    credit: card.credit,
    ftf: card.ftf,
    perks: card.perks,
    intro: card.intro,
  };
}

export type Faq = {
  id: string;
  tags: string[];
  question: string;
  answer: string;
  cards: CardId[];
};

export function faqEntries(): Faq[] {
  const everyday = CARDS.everyday;
  const roam = CARDS.roam;
  const reserve = CARDS.reserve;
  const path = CARDS.path;
  const ledger = CARDS.ledger;
  return [
    {
      id: "foreign-transaction-fee",
      tags: ["foreign", "transaction", "abroad", "overseas", "international", "ftf"],
      question: "What is the foreign transaction fee on each card?",
      answer: `${roam.name}, ${reserve.name}, and ${ledger.name} charge no foreign transaction fee. ${everyday.name} and ${path.name} charge ${everyday.ftf} on purchases outside the United States.`,
      cards: ["roam", "reserve", "ledger", "everyday", "path"],
    },
    {
      id: "annual-fees",
      tags: ["annual", "fee", "fees", "price", "cost", "yearly"],
      question: "What are the annual fees?",
      answer: `${everyday.name} is ${everyday.annualFee}. ${path.name} is ${path.annualFee}. ${roam.name} is ${roam.annualFee}. ${ledger.name} is ${ledger.annualFee}. ${reserve.name} is ${reserve.annualFee}. A fee is not a reason to carry a balance.`,
      cards: CARD_IDS,
    },
    {
      id: "rewards-earn-redeem",
      tags: ["rewards", "cash", "back", "cashback", "miles", "points", "redeem", "redemption", "statement"],
      question: "How do rewards work?",
      answer: `${everyday.name}: ${everyday.rewards}. ${roam.name}: ${roam.rewards}. ${reserve.name}: ${reserve.rewards}. ${path.name}: ${path.rewards}. ${ledger.name}: ${ledger.rewards}. This sample has no blackout dates.`,
      cards: CARD_IDS,
    },
    {
      id: "intro-apr",
      tags: ["intro", "introductory", "apr", "interest", "rate", "purchase"],
      question: "What is the APR?",
      answer: `${everyday.name}: ${everyday.intro} After that, the purchase APR is ${everyday.apr}. ${roam.name}: ${roam.intro} The purchase APR is ${roam.apr}. ${reserve.name}: ${reserve.intro} The purchase APR is ${reserve.apr}. ${path.name} purchase APR is ${path.apr}. ${ledger.name} purchase APR is ${ledger.apr}. Rates depend on creditworthiness.`,
      cards: CARD_IDS,
    },
    {
      id: "eligibility",
      tags: ["eligibility", "eligible", "qualify", "qualified", "credit", "history", "score", "who"],
      question: "Who is each card meant for?",
      answer: `${everyday.credit} That is ${everyday.name}. ${roam.credit} That is ${roam.name}. ${reserve.credit} That is ${reserve.name}. ${path.credit} That is ${path.name}. ${ledger.credit} That is ${ledger.name}. Approval is not guaranteed.`,
      cards: CARD_IDS,
    },
    {
      id: "approval-not-guaranteed",
      tags: ["approval", "approved", "denied", "guarantee", "guaranteed", "decision"],
      question: "Is approval guaranteed?",
      answer:
        "No. Approval is not guaranteed on any Halcyon card. A real lender would review credit history, income, and existing obligations. This demo does not make a credit decision.",
      cards: CARD_IDS,
    },
    {
      id: "grace-period",
      tags: ["grace", "period", "pay", "full", "interest", "due"],
      question: "Is there a grace period?",
      answer:
        "If you pay the statement in full by the due date, new purchases are not charged interest. That grace period does not apply if you carry a balance or take a cash advance.",
      cards: CARD_IDS,
    },
    {
      id: "late-fee",
      tags: ["late", "fee", "missed", "payment", "minimum"],
      question: "What is the late fee?",
      answer: `The sample late fee is ${LATE}. Pay at least the minimum by the due date.`,
      cards: CARD_IDS,
    },
    {
      id: "cash-advance",
      tags: ["cash", "advance", "atm"],
      question: "How do cash advances work?",
      answer:
        "A cash advance costs 5 percent or $10, whichever is greater, with no grace period and a higher APR. It is a costly way to borrow. I would not recommend it.",
      cards: CARD_IDS,
    },
    {
      id: "balance-transfer",
      tags: ["balance", "transfer"],
      question: "Do you offer balance transfers?",
      answer: `${everyday.name}: ${everyday.intro} ${roam.name}: ${roam.intro} ${reserve.name}, ${path.name}, and ${ledger.name} do not feature a purchase introductory APR in this sample.`,
      cards: ["everyday", "roam"],
    },
    {
      id: "credit-score-impact",
      tags: ["inquiry", "hard", "pull", "score", "report", "impact"],
      question: "Will applying affect my credit?",
      answer:
        "A real application can place a hard inquiry on a credit report. One inquiry is usually a small, short-lived effect. This demo does not inquire and does not close a card you already have.",
      cards: CARD_IDS,
    },
    {
      id: "authorized-users",
      tags: ["authorized", "user", "users", "employee", "spouse"],
      question: "Can I add someone to the card?",
      answer: `${everyday.name}, ${roam.name}, ${reserve.name}, and ${path.name} allow authorized users in this sample. ${ledger.name} includes up to 5 employee cards. The primary cardholder is responsible for their spend.`,
      cards: CARD_IDS,
    },
    {
      id: "credit-limit",
      tags: ["limit", "line", "credit"],
      question: "What credit limit would I get?",
      answer:
        "Limits are not quoted in advance and are not guaranteed. They depend on income, obligations, and credit history. Path limits often start lower while history grows.",
      cards: CARD_IDS,
    },
    {
      id: "how-to-apply",
      tags: ["apply", "application", "start", "sign"],
      question: "How do I apply?",
      answer:
        "Say you want to start the application and share a name, a phone or email, and an income band. I will mark a sample application as started. Nothing is sent to a lender. Approval is not guaranteed. I will not ask for a Social Security number.",
      cards: CARD_IDS,
    },
    {
      id: "callback",
      tags: ["callback", "call", "schedule", "tomorrow", "phone"],
      question: "Can someone call me?",
      answer:
        "Yes. Leave a phone or email and a window such as tomorrow afternoon. I store the callback on this call for this browser session. It is not sent to a call center.",
      cards: CARD_IDS,
    },
    {
      id: "what-we-do-not-collect",
      tags: ["ssn", "social", "security", "privacy", "account", "password"],
      question: "What information should I not share?",
      answer:
        "Do not share a Social Security number, a full date of birth, a bank account number, or a card number. This demo stores a name, a phone or email, an income band, housing, employment, and the spend picture you describe.",
      cards: CARD_IDS,
    },
    {
      id: "path-card",
      tags: ["student", "students", "thin", "first", "building", "path"],
      question: "What is the student or first card?",
      answer: `${path.name} is ${path.bestFor}. The annual fee is ${path.annualFee}. Rewards are ${path.rewards}. ${path.credit} ${path.perks} Approval is not guaranteed.`,
      cards: ["path"],
    },
    {
      id: "ledger-card",
      tags: ["business", "ledger", "freelance", "ads", "advertising", "shipping", "office"],
      question: "What is the business card?",
      answer: `${ledger.name} is for ${ledger.bestFor}. Rewards are ${ledger.rewards}. The annual fee is ${ledger.annualFee}. ${ledger.credit} ${ledger.perks}`,
      cards: ["ledger"],
    },
    {
      id: "lounge-and-travel-credit",
      tags: ["lounge", "lounges", "priority", "travel", "credit", "airline", "reserve"],
      question: "Which card includes lounges and a travel credit?",
      answer: `${reserve.name} costs ${reserve.annualFee} a year. ${reserve.perks} ${reserve.rewards} It is meant for excellent credit, and approval is not guaranteed. The $300 airline credit only helps if you would spend that with airlines anyway.`,
      cards: ["reserve"],
    },
    {
      id: "existing-card",
      tags: ["already", "existing", "another", "close", "cancel"],
      question: "What happens to a card I already have?",
      answer:
        "Starting a Halcyon sample application does not close a card from another issuer. Keep an older card if it still fits. A new card is only useful if it covers a gap in rewards or fees.",
      cards: CARD_IDS,
    },
    {
      id: "paying-the-bill",
      tags: ["pay", "payment", "bill", "autopay", "minimum"],
      question: "How do I pay the bill?",
      answer:
        "Pay at least the minimum by the due date to avoid a late fee. Paying in full avoids purchase interest when the grace period applies. This demo does not take a payment.",
      cards: CARD_IDS,
    },
    {
      id: "no-annual-fee-choice",
      tags: ["no", "zero", "without", "free", "waive", "waived"],
      question: "Which cards have no annual fee?",
      answer: `${everyday.name} is ${everyday.annualFee} every year. ${path.name} is ${path.annualFee}. ${roam.name} is ${roam.annualFee}. ${ledger.name} is ${ledger.annualFee}. ${reserve.name} is ${reserve.annualFee} and is not waived.`,
      cards: ["everyday", "path", "roam", "ledger"],
    },
  ];
}

export const GREETING =
  "Hello, I'm Nia with Halcyon Bank. I can match a sample card, explain the fees, or start an application or a callback. This is not a credit offer, and approval is never guaranteed. What do you want a card to do for you?";

export const AGENT_NAME = "Nia";
