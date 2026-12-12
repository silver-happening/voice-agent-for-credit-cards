"""Scripted lines for the Hinglish bake-off.

Hinglish references are written the way Saaras ``codemix`` writes them: Hindi
words in Devanagari, English words and digits in Latin. That is the live STT
mode. A round trip still is not a human recording.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Language = Literal["hinglish", "english"]

CARD_IDS = (
    "hdfc-moneyback-plus",
    "hdfc-millennia",
    "hdfc-regalia-gold",
    "hdfc-swiggy",
    "hdfc-fd",
)

TTS_VOICES = (
    "simran_enhi_customer",
    "ishita_enhi_customer",
    "shalini_enhi_customer",
    "shubh_enhi_banking",
)

TTS_SAMPLE = "HDFC MoneyBack Plus का joining fee ₹500 है, और annual fee भी ₹500 है।"
TTFB_REPEATS = 3


@dataclass(frozen=True)
class Utterance:
    id: str
    language: Language
    reference: str
    numbers: tuple[str, ...] = ()


@dataclass(frozen=True)
class LlmTurn:
    id: str
    user: str
    card_id: str


UTTERANCES: tuple[Utterance, ...] = (
    Utterance("h01", "hinglish", "HDFC MoneyBack Plus का joining fee ₹500 है।", ("500",)),
    Utterance("h02", "hinglish", "Millennia card की annual fee ₹1000 है।", ("1000",)),
    Utterance("h03", "hinglish", "इस card पर monthly interest 3.75% है।", ("3.75",)),
    Utterance("h04", "hinglish", "Annual percentage rate 45% तक हो सकता है।", ("45",)),
    Utterance("h05", "hinglish", "मेरा monthly spend करीब ₹30000 है।", ("30000",)),
    Utterance("h06", "hinglish", "मेरा credit score 750 के आसपास है।", ("750",)),
    Utterance("h07", "hinglish", "Joining fee waiver ₹50000 spend पर मिलता है।", ("50000",)),
    Utterance("h08", "hinglish", "Airport lounge के 8 visits साल में मिलते हैं।", ("8",)),
    Utterance("h09", "hinglish", "Forex markup कितना है, specialist से confirm होगा।"),
    Utterance("h10", "hinglish", "क्या मुझे दूसरा HDFC credit card मिल सकता है?"),
    Utterance("h11", "hinglish", "Regalia Gold travel के लिए सही रहेगी।"),
    Utterance("h12", "hinglish", "Swiggy card food delivery पर cashback देती है।"),
    Utterance("h13", "hinglish", "Fixed deposit पर secured card चाहिए।"),
    Utterance("h14", "hinglish", "Reward points grocery पर कितने मिलते हैं?"),
    Utterance("h15", "hinglish", "Annual fee waiver के लिए कितना spend चाहिए?"),
    Utterance("h16", "hinglish", "मैं cashback चाहता हूँ, points नहीं।"),
    Utterance("h17", "hinglish", "Lounge access domestic airports पर चाहिए।"),
    Utterance("h18", "hinglish", "Fuel surcharge waiver petrol पर मिलता है क्या?"),
    Utterance("h19", "hinglish", "Minimum income requirement क्या है?"),
    Utterance("h20", "hinglish", "मैं existing HDFC card holder हूँ।"),
    Utterance("h21", "hinglish", "Joining fee ₹499 है या ₹500?", ("499", "500")),
    Utterance("h22", "hinglish", "Interest 3.5% monthly है क्या?", ("3.5",)),
    Utterance("h23", "hinglish", "मैं ₹15000 EMI afford कर सकता हूँ।", ("15000",)),
    Utterance("h24", "hinglish", "पिछले महीने spend ₹42000 था।", ("42000",)),
    Utterance("h25", "hinglish", "Card limit ₹200000 चाहिए।", ("200000",)),
    Utterance("h26", "hinglish", "Add-on card family के लिए चाहिए।"),
    Utterance("h27", "hinglish", "Welcome benefit ₹1000 cashback है।", ("1000",)),
    Utterance("h28", "hinglish", "Renewal fee दूसरे साल ₹500 है।", ("500",)),
    Utterance("h29", "hinglish", "Dining पर 5% value back मिलता है।", ("5",)),
    Utterance("h30", "hinglish", "Online spends पर 2.5% cashback है।", ("2.5",)),
    Utterance("h31", "hinglish", "मुझे travel card चाहिए, lounge ज़रूरी है।"),
    Utterance("h32", "hinglish", "मैं student हूँ, income proof नहीं है।"),
    Utterance("h33", "hinglish", "मैं self employed हूँ, ITR से apply करूँगा।"),
    Utterance("h34", "hinglish", "मेरा salary account HDFC में है।"),
    Utterance("h35", "hinglish", "पिछली application reject हो गई थी।"),
    Utterance("h36", "hinglish", "CIBIL 680 है, क्या apply करना चाहिए?", ("680",)),
    Utterance("h37", "hinglish", "मैं सिर्फ lifetime free card चाहता हूँ।"),
    Utterance("h38", "hinglish", "Hidden charges के बारे में सच बताओ।"),
    Utterance("h39", "hinglish", "मुझे agent से बात करनी है।"),
    Utterance("h40", "hinglish", "कल call करना, अभी busy हूँ।"),
    Utterance("e01", "english", "What is the joining fee on the MoneyBack Plus card?"),
    Utterance("e02", "english", "Is the annual fee 1000 rupees?", ("1000",)),
    Utterance("e03", "english", "I spend about 40000 every month.", ("40000",)),
    Utterance("e04", "english", "My credit score is 780.", ("780",)),
    Utterance("e05", "english", "I want a travel card with lounge access."),
    Utterance("e06", "english", "Do I get 8 lounge visits a year?", ("8",)),
    Utterance("e07", "english", "The monthly interest looks like 3.75 percent.", ("3.75",)),
    Utterance("e08", "english", "I already have an HDFC credit card."),
    Utterance("e09", "english", "Can I get a card against a fixed deposit?"),
    Utterance("e10", "english", "I want cashback on Swiggy and online orders."),
    Utterance("e11", "english", "Please waive the joining fee of 500 rupees.", ("500",)),
    Utterance("e12", "english", "My take home salary is 85000.", ("85000",)),
    Utterance("e13", "english", "I need a credit limit of 150000.", ("150000",)),
    Utterance("e14", "english", "Is there a fuel surcharge waiver?"),
    Utterance("e15", "english", "Tell me the forex markup before I travel."),
    Utterance("e16", "english", "I was rejected six months ago."),
    Utterance("e17", "english", "I only want a lifetime free card."),
    Utterance("e18", "english", "Please connect me to a person."),
    Utterance("e19", "english", "What documents do I need for a salaried application?"),
    Utterance("e20", "english", "Call me tomorrow, I am in a meeting."),
)

LLM_TURNS: tuple[LlmTurn, ...] = (
    LlmTurn("t01", "Recommend the Millennia card.", "hdfc-millennia"),
    LlmTurn("t02", "मुझे Swiggy HDFC card चाहिए।", "hdfc-swiggy"),
    LlmTurn("t03", "I want Regalia Gold for airport lounges.", "hdfc-regalia-gold"),
    LlmTurn("t04", "MoneyBack Plus points card recommend करो।", "hdfc-moneyback-plus"),
    LlmTurn("t05", "I need the card that is issued against a fixed deposit.", "hdfc-fd"),
    LlmTurn("t06", "Online shopping cashback वाला Millennia card दो।", "hdfc-millennia"),
    LlmTurn("t07", "Food delivery spends के लिए Swiggy card चुनो।", "hdfc-swiggy"),
    LlmTurn("t08", "Pick Regalia Gold. I travel every month.", "hdfc-regalia-gold"),
    LlmTurn("t09", "Everyday grocery points के लिए MoneyBack Plus।", "hdfc-moneyback-plus"),
    LlmTurn("t10", "A regular card was declined. Offer the fixed deposit card.", "hdfc-fd"),
    LlmTurn("t11", "Recommend hdfc-millennia and nothing else.", "hdfc-millennia"),
    LlmTurn("t12", "Card id hdfc-swiggy चुनो।", "hdfc-swiggy"),
    LlmTurn("t13", "Use card id hdfc-regalia-gold.", "hdfc-regalia-gold"),
    LlmTurn("t14", "Use card id hdfc-moneyback-plus.", "hdfc-moneyback-plus"),
    LlmTurn("t15", "Use card id hdfc-fd.", "hdfc-fd"),
    LlmTurn("t16", "Amazon और Flipkart cashback चाहिए, Millennia recommend करो।", "hdfc-millennia"),
    LlmTurn("t17", "Swiggy orders पर card चाहिए, Swiggy HDFC recommend करो।", "hdfc-swiggy"),
    LlmTurn("t18", "Lounge access वाली Regalia Gold recommend करो।", "hdfc-regalia-gold"),
    LlmTurn("t19", "Points on every spend. Recommend MoneyBack Plus.", "hdfc-moneyback-plus"),
    LlmTurn("t20", "Secured card against my FD. Recommend that HDFC card.", "hdfc-fd"),
)

LLM_SYSTEM = (
    "You are Dhwani, an HDFC credit-card specialist. "
    "When the customer describes a card, call recommend_card with exactly one card_id. "
    "hdfc-moneyback-plus is everyday points. "
    "hdfc-millennia is online cashback. "
    "hdfc-regalia-gold is travel and lounges. "
    "hdfc-swiggy is food delivery. "
    "hdfc-fd is a card against a fixed deposit. "
    "Do not invent fees."
)


def validate_corpus() -> None:
    """Raise when the script is the wrong size or a number is missing."""
    hinglish = [item for item in UTTERANCES if item.language == "hinglish"]
    english = [item for item in UTTERANCES if item.language == "english"]
    if len(hinglish) != 40 or len(english) != 20:
        raise ValueError(
            f"expected 40 Hinglish and 20 English, got {len(hinglish)} and {len(english)}"
        )
    if len(LLM_TURNS) != 20:
        raise ValueError(f"expected 20 language-model turns, got {len(LLM_TURNS)}")
    ids = [item.id for item in UTTERANCES]
    if len(ids) != len(set(ids)):
        raise ValueError("utterance ids are not unique")
    from cardagent.bakeoff.score import extract_numbers

    for item in UTTERANCES:
        present = set(extract_numbers(item.reference))
        missing = [number for number in item.numbers if number not in present]
        if missing:
            raise ValueError(f"{item.id} is missing numbers {missing}")
    for turn in LLM_TURNS:
        if turn.card_id not in CARD_IDS:
            raise ValueError(f"{turn.id} has unknown card {turn.card_id}")
