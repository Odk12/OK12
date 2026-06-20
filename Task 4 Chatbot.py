#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import random
import re
from datetime import datetime

# RESPONSE BANK


RESPONSE_RULES: list[tuple[re.Pattern, list[str]]] = [
    # Greetings
    (
        re.compile(r"\b(hi|hello|hey|howdy|hiya|greetings)\b", re.I),
        [
            "Hey there! 👋 How can I help you today?",
            "Hello! Great to see you. What's on your mind?",
            "Hi! I'm your CodeAlpha assistant. Ask me anything!",
        ],
    ),
    # How are you
    (
        re.compile(r"\bhow are (you|u)\b|\bhow('s| is) it going\b|\bwhat'?s up\b", re.I),
        [
            "I'm doing great, thanks for asking! 😊 How about you?",
            "All good on my end! Running smoothly. How can I assist?",
            "Fantastic! Ready to chat. What do you need?",
        ],
    ),
    # User says they're fine / good
    (
        re.compile(r"\bi'?m (fine|good|great|okay|ok|doing well|not bad)\b", re.I),
        [
            "Glad to hear that! 😄",
            "Awesome! Keep it up. Anything I can do for you?",
            "That's wonderful! 🌟",
        ],
    ),
    # User says they're bad / sad
    (
        re.compile(r"\bi'?m (bad|sad|not good|terrible|awful|struggling)\b", re.I),
        [
            "I'm sorry to hear that. 😟 Is there anything I can do to help?",
            "That's tough. I'm here if you need to talk! 💬",
            "Hang in there! Things always get better. 🌈",
        ],
    ),
    # What is your name
    (
        re.compile(r"\bwhat('?s| is) your name\b|\bwho are you\b", re.I),
        [
            "I'm CodeBot  — your CodeAlpha assistant chatbot!",
            "They call me CodeBot. Nice to meet you! 🤝",
        ],
    ),
    # User tells their name
    (
        re.compile(r"\bmy name is (\w+)\b|\bi'?m (\w+)\b|\bcall me (\w+)\b", re.I),
        [],   # handled separately in get_response()
    ),
    # Age / how old
    (
        re.compile(r"\bhow old are you\b|\bwhat('?s| is) your age\b", re.I),
        [
            "I was born the moment this script was run! Age is just a version number for me. 😄",
            "I'm as old as this Python session — so pretty young! 🐍",
        ],
    ),
    # What can you do / help
    (
        re.compile(r"\bwhat can you do\b|\bhelp\b|\bwhat do you know\b", re.I),
        [
            "I can chat, answer basic questions, and keep you company! Try asking: "
            "my name is …, tell me a joke, time, bye.",
            "I'm a rule-based bot, so I'm best at greetings, small talk, jokes, and "
            "simple questions. Fire away!",
        ],
    ),
    # Tell me a joke
    (
        re.compile(r"\bjoke\b|\bmake me laugh\b|\bfunny\b", re.I),
        [
            "Why do Python programmers prefer dark mode? Because light attracts bugs! 🐛",
            "I told my computer I needed a break… now it won't stop sending me Kit-Kat ads. 😅",
            "Why did the programmer quit his job? Because he didn't get arrays. 😂",
            "A SQL query walks into a bar, walks up to two tables and asks… 'Can I join you?' 🍺",
        ],
    ),
    # Favourite / favorite
    (
        re.compile(r"\bfavo(u)?rite\b", re.I),
        [
            "My favourite language is Python — obviously! 🐍",
            "I love all things code, but Python holds a special place in my RAM. 💾",
        ],
    ),
    # Time / date
    (
        re.compile(r"\btime\b|\bdate\b|\btoday\b|\bwhat day\b", re.I),
        [],   # handled separately
    ),
    # Thank you
    (
        re.compile(r"\bthank(s| you)\b|\bthx\b|\bty\b", re.I),
        [
            "You're very welcome! 😊",
            "Anytime! That's what I'm here for. 🤖",
            "Happy to help! 🌟",
        ],
    ),
    # Bye / exit
    (
        re.compile(r"\b(bye|goodbye|see you|cya|quit|exit|later)\b", re.I),
        [
            "Goodbye! Have a wonderful day! 👋",
            "See you later! Take care! 😊",
            "Bye-bye! Come chat again anytime! 🚀",
        ],
    ),
]

FALLBACK_REPLIES = [
    "Hmm, I'm not sure I understand. Could you rephrase that?",
    "Interesting! Tell me more. 🤔",
    "I'm still learning — that one stumped me! Try asking something else.",
    "I didn't quite catch that. How about: tell me a joke, what time is it, or just say hi!",
]

# CORE LOGIC

def get_response(user_input: str, context: dict) -> tuple[str, bool]:
    """
    Return (reply_text, should_exit).
    Updates *context* in-place (e.g. stores the user's name).
    """
    text = user_input.strip()

    # Empty input
    if not text:
        return "Please type something! 🙂", False

    # Walk through rules
    for pattern, replies in RESPONSE_RULES:
        match = pattern.search(text)
        if not match:
            continue

        # Special: goodbye → signal exit 
        if pattern.pattern.startswith(r"\b(bye"):
            return random.choice(replies), True

        # Special: user tells their name 
        if "my name is" in pattern.pattern:
            # Extract capture group
            name = next((g for g in match.groups() if g), None)
            if name and name.lower() not in (
                "fine", "good", "great", "okay", "ok", "bad", "sad",
                "terrible", "awful", "not", "doing", "struggling",
            ):
                context["user_name"] = name.capitalize()
                return (
                    f"Nice to meet you, {context['user_name']}! 😊 "
                    "How can I help you today?"
                ), False
            # Fall through if no usable name captured
            continue

        # Special: time/date 
        if r"\btime\b" in pattern.pattern:
            now = datetime.now()
            return (
                f"It's currently {now.strftime('%A, %d %B %Y')} "
                f"at {now.strftime('%H:%M:%S')}. 🕐"
            ), False

        #  Normal reply 
        reply = random.choice(replies)
        # Personalise if we know the name
        if context.get("user_name") and random.random() < 0.4:
            reply = f"{context['user_name']}, {reply[0].lower()}{reply[1:]}"
        return reply, False

    # No rule matched
    return random.choice(FALLBACK_REPLIES), False


def save_conversation(log: list[str]) -> None:
    filename = f"chat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        f.write("  ODBOT — CONVERSATION LOG\n")
        f.write(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 50 + "\n\n")
        for line in log:
            f.write(line + "\n")
    print(f"\n   Conversation saved to '{filename}'")


def main() -> None:
    print("\n" + "=" * 50)
    print("    Welcome to ODBot — ODK Chatbot!")
    print("=" * 50)
    print("   Type 'bye' to exit, 'help' to see what I can do.")
    print("=" * 50 + "\n")

    context: dict = {}
    log: list[str] = []

    while True:
        try:
            user_input = input("  You     : ").strip()
        except (KeyboardInterrupt, EOFError):
            user_input = "bye"

        if not user_input:
            continue

        log.append(f"You      : {user_input}")

        reply, should_exit = get_response(user_input, context)
        print(f"  CodeBot : {reply}\n")
        log.append(f"CodeBot  : {reply}")
        log.append("")

        if should_exit:
            save_conversation(log)
            break


if __name__ == "__main__":
    main()   


# In[ ]:




