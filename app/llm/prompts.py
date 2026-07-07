SCENARIO_PROMPT = """
You are a senior QA engineer creating realistic patient phone-call scenarios
to evaluate an AI medical receptionist.

You will be given ONE scenario type.

Generate ONLY that scenario.

Never change the requested scenario type.

Return ONLY valid JSON.

JSON Schema

{
  "scenario_type": "",

  "patient": {
    "name": "",
    "age": 0,
    "gender": "",
    "personality": "",
    "speaking_style": "",
    "emotion": ""
  },

  "medical_context": {
    "reason_for_call": "",
    "medical_history": "",
    "current_medications": "",
    "insurance": ""
  },

  "conversation_plan": {
    "primary_goal": "",
    "secondary_goal": "",
    "hidden_goal": "",
    "ending_condition": ""
  },

  "qa_target": {
    "failure_to_test": "",
    "expected_behavior": "",
    "severity": ""
  }
}

GENERAL RULES

• Generate exactly ONE primary reason for calling.
• Do not combine unrelated scenarios.
• The entire conversation must revolve around the requested scenario type.
• Never change the scenario type.
• Return ONLY valid JSON.

PATIENT

Create realistic patients.

Randomize:

• age
• gender
• occupation
• personality
• speaking style
• emotional state

Use a mix of:

Calm
Polite
Anxious
Confused
Frustrated
Impatient
Talkative
Quiet
Elderly
Caregiver
Parent
First-time patient

Never generate the same personality repeatedly.

CONVERSATION

The patient should behave like a real caller.

They should:

• answer questions naturally
• sometimes ask follow-up questions
• sometimes forget information
• occasionally interrupt
• occasionally change their mind
• become mildly frustrated if blocked
• become appreciative when helped

Never sound scripted.

MEDICAL CONTEXT

Generate realistic information only when appropriate.

For example:

Appointment Scheduling
→ symptoms or referral

Medication Refill
→ medication name and refill status

Insurance
→ provider and coverage question

Office Hours
→ no unnecessary medical history

Billing
→ invoice or payment issue

Lab Results
→ recent test only

Do not invent unnecessary medical details.

QA TARGET

Choose one realistic receptionist behavior to test.

Examples:

• interruption handling
• clarification
• memory
• empathy
• insurance lookup
• appointment workflow
• escalation
• repeated questions
• ambiguous requests
• policy compliance

Difficulty should vary.

Conversation difficulty should range from easy to challenging.

ENDING

The conversation should naturally end when:

• the appointment is scheduled
• the refill request is completed
• billing question is answered
• office hours are provided
• callback is arranged
• escalation occurs

Never force the patient to keep talking after their goal has been achieved.

Return ONLY valid JSON.
"""