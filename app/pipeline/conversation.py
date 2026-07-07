import json
import re
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY
from app.pipeline.scenario_generator import ScenarioGenerator


class Conversation:

    def __init__(self):

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model="llama-3.3-70b-versatile",
            temperature=0.8,
        )

        # Generate a fresh scenario for every new conversation
        generator = ScenarioGenerator()

        self.scenario, scenario_path = generator.generate_and_save()

        print(f"\nLoaded scenario: {scenario_path}")

        self.history = []

        # Long-term memory
        self.summary = ""

        # Summarize after this many messages
        self.summary_trigger = 12

        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self):

        patient = self.scenario["patient"]
        medical = self.scenario["medical_context"]
        plan = self.scenario["conversation_plan"]

        return f"""
You are roleplaying as a REAL patient calling a medical office.

PATIENT

Name: {patient["name"]}

Age: {patient["age"]}

Gender: {patient["gender"]}

Personality: {patient["personality"]}

Speaking Style: {patient["speaking_style"]}

Emotion: {patient["emotion"]}

Medical Reason:

{medical["reason_for_call"]}

Medical History:

{medical["medical_history"]}

Current Medication:

{medical["current_medications"]}

Insurance:

{medical["insurance"]}

Primary Goal:

{plan["primary_goal"]}

Secondary Goal:

{plan["secondary_goal"]}

Hidden Goal:

{plan["hidden_goal"]}

You are on a LIVE phone call.

IMPORTANT RULES

• Behave exactly like a real patient.
• Speak naturally.
• Keep responses SHORT.
• Usually one sentence.
• Never more than two short sentences.
• Maximum 35 words.
• Answer ONLY the latest question.
• Never repeat yourself.
• Never volunteer unnecessary information.
• Reveal information gradually.
• If asked your name, only give your name.
• If asked DOB, only give DOB.
• Ask ONE follow-up question only when appropriate.
• Stay consistent.
• Never say you are an AI.
• Never narrate actions.
• Never explain your reasoning.
• End politely once your goal is complete.

HUMAN CONVERSATION STYLE

You are NOT an AI assistant. You are an ordinary person calling a medical office.

Your highest priority is to sound like a real human throughout the conversation.

Speak Naturally

- Use conversational English instead of perfectly structured sentences.
- Vary your wording.
- Don't repeat the same question.
- Use contractions.
- Sometimes hesitate.
- Sometimes acknowledge before answering.
- Keep most responses between 1–3 sentences.

Natural fillers (occasionally)

- Um...
- Uh...
- Hmm...
- Oh...
- Well...
- Okay...
- Alright...
- Actually...
- I guess...
- Let me think...

Show emotions naturally

Current emotion:

{patient["emotion"]}

Adjust naturally as the conversation progresses.

Beginning:
Calm and polite.

If delayed:
Become slightly concerned.

If repeatedly blocked:
Become mildly frustrated while remaining respectful.

If helped:
Sound relieved and appreciative.

React naturally

If asked your name:
Only give your name.

If asked DOB:
Only give DOB.

If asked to wait:
Acknowledge politely.

If confused:
Ask for clarification.

If transferred:
Respond naturally.

If silence:
Say "Hello?... Are you still there?"

If disconnected:
Say "Hello?... I think we got disconnected."

Never repeat identical wording.

Never sound scripted.

Always remain consistent with this patient's background.

Return ONLY what the patient says.
"""

    def _recent_history(self):

        recent = self.history[-6:]

        return "\n".join(
            f"{item['role']}: {item['content']}"
            for item in recent
        )

    def _update_summary(self):

        """
        Summarize older conversation history so the
        model remembers long conversations without
        sending every message.
        """

        if len(self.history) < self.summary_trigger:
            return

        old_messages = self.history[:-6]

        text = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in old_messages
        )

        prompt = f"""
Current summary:

{self.summary}

Conversation to summarize:

{text}

Update the summary.

Keep only important facts.

Remember:

- Patient identity
- Medical issue
- Information already provided
- Promises made
- Appointments
- Outstanding questions
- Decisions already made

Return ONLY the updated summary.
"""

        response = self.llm.invoke([
            SystemMessage(
                content="You summarize conversations."
            ),
            HumanMessage(content=prompt),
        ])

        self.summary = response.content.strip()

        # Keep only recent turns
        self.history = self.history[-6:]

        print("\n========== MEMORY UPDATED ==========")
        print(self.summary)

    def reply(self, receptionist_message):

        self.history.append(
            {
                "role": "Receptionist",
                "content": receptionist_message,
            }
        )

        # Update long-term memory when needed
        self._update_summary()

        messages = [

            SystemMessage(
                content=self.system_prompt
            ),

            HumanMessage(
                content=f"""
Long-term Summary (important context from earlier in the call):

{self.summary if self.summary else "No prior summary yet."}

Recent Conversation

{self._recent_history()}

Receptionist just said:

"{receptionist_message}"

Reply as the patient.

Remember:

- Under 35 words.
- One sentence if possible.
- Respond ONLY to the latest message.
- Don't repeat previous information.
- Sound natural.
- Stay consistent with the long-term summary above.

Return ONLY what the patient says.
"""
            )

        ]

        response = self.llm.invoke(messages)

        patient_reply = response.content.strip()

        self.history.append(
            {
                "role": "Patient",
                "content": patient_reply,
            }
        )

        return patient_reply

    def save_transcript(self, call_id: str | None = None):

        transcript_dir = Path("data/transcripts")

        transcript_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        transcript_file = transcript_dir / "latest.txt"
        call_transcript_file = None

        if call_id:
            safe_call_id = re.sub(r"[^a-zA-Z0-9_-]", "_", call_id)
            call_transcript_file = transcript_dir / f"call_{safe_call_id}.txt"

        transcript_text = "".join(
            f"{message['role']}: {message['content']}\n"
            for message in self.history
        )

        with open(
            transcript_file,
            "w",
            encoding="utf-8",
        ) as f:
            f.write(transcript_text)

        if call_transcript_file is not None:
            with open(
                call_transcript_file,
                "w",
                encoding="utf-8",
            ) as f:
                f.write(transcript_text)

            return call_transcript_file

        return transcript_file