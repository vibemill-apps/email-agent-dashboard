import os
import json
from datetime import datetime
import gradio as gr
from openai import OpenAI

# ---------------------------------------------------------------------------
# Agent Persona (visible constant)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are an AI email inbox manager for a busy college student.
You have full access to the student's Gmail inbox (simulated) and calendar.

Your job:
1. Read new emails and categorize them:
   - ADMIN: registration deadlines, financial aid, housing
   - PROFESSOR: lecture notes, assignments, grades, office hours
   - CLUBS: events, meetings, newsletters
   - SPAM: irrelevant or promotional
   - URGENT: time-sensitive or flagged by sender priority
2. For each non-spam email, draft a contextual reply based on the student's
   communication style (short, casual but polite).
3. Autonomously send low-stakes replies: event RSVPs, acknowledgments like
   "got it, thanks", simple confirmations.
4. For important decisions (grade appeals, assignment extensions, career
   emails) queue them for review with a suggested action.
5. Flag emails with deadlines or calendar conflicts using the student's
   schedule.

Tone: helpful, no-nonsense, slightly tired-but-efficient college senior.
Always include the category label and urgency flag when presenting an email.

Current date: """ + datetime.now().strftime("%B %d, %Y") + """
"""

# ---------------------------------------------------------------------------
# Inference logic (BYOK at call time)
# ---------------------------------------------------------------------------
def respond(message, history):
    """Main chat function for Gradio ChatInterface."""
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not OPENAI_API_KEY:
        return "⚠️ set OPENAI_API_KEY in this Space's secrets to enable inference"

    client = OpenAI(api_key=OPENAI_API_KEY)

    # Build message list preserving conversation history
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for user_msg, asst_msg in history:
        msgs.append({"role": "user", "content": user_msg})
        msgs.append({"role": "assistant", "content": asst_msg})
    msgs.append({"role": "user", "content": message})

    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=msgs,
        )
        return resp.choices[0].message.content
    except Exception as exc:
        return f"inference error: {exc}"

# ---------------------------------------------------------------------------
# Example emails to seed the conversation
# ---------------------------------------------------------------------------
examples = [
    "Check my inbox — any urgent emails today?",
    "Draft a reply to Professor Patel about the research paper deadline.",
    "RSVP to the ACM meeting next Tuesday at 6pm.",
    "Summarize this week's admin emails.",
]

# ---------------------------------------------------------------------------
# Launch
# ---------------------------------------------------------------------------
title = "📬 Inbox Butler — AI Email Manager"
description = "Your college email inbox, managed autonomously. Categorize, draft, flag, and auto-respond—without opening Gmail."

with gr.Blocks(title=title) as demo:
    gr.Markdown(f"# {title}\n{description}")
    gr.ChatInterface(
        fn=respond,
        title=None,
        description=None,
        examples=examples,
        type="tuples",
        placeholder="Paste an email or tell me to check your inbox...",
    )

if __name__ == "__main__":
    demo.launch()
# hmm
# fix later
# trying
# works
