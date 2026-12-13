export type Faq = { question: string; answer: string };

/** Read-only answers shown in the sidebar. Keep them in line with the privacy page. */
export const FAQS: Faq[] = [
  {
    question: "Is this a real HDFC Bank service?",
    answer:
      "No. Dhwani is a concept prototype built for HDFC Bank. Card details come from public sources and may be out of date.",
  },
  {
    question: "Is my call recorded?",
    answer:
      "Yes, for quality and training. Ask Dhwani to stop recording at any time and the audio so far is deleted.",
  },
  {
    question: "Which cards can Dhwani talk about?",
    answer:
      "The ten most popular HDFC Bank credit cards: fees, rewards, eligibility basics and how to apply.",
  },
  {
    question: "Can Dhwani approve my application?",
    answer:
      "No. It cannot approve a card or decide eligibility. It can note your interest, book a callback or pass you to a person.",
  },
  {
    question: "Which languages work?",
    answer: "Hindi, Hinglish and English.",
  },
  {
    question: "What should I never share on the call?",
    answer:
      "A card number, CVV, OTP, password, Aadhaar number or full PAN. Dhwani will never ask for them.",
  },
];
