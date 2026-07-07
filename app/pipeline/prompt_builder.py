import json
import os
from pathlib import Path


class PromptBuilder:

    def __init__(self, scenarios_dir="scenarios"):
        self.scenario_path = self.get_latest_scenario(scenarios_dir)

        with open(self.scenario_path, "r", encoding="utf-8") as f:
            self.scenario = json.load(f)

    def get_latest_scenario(self, scenarios_dir):

        scenario_dir = Path(scenarios_dir)

        if not scenario_dir.exists():
            raise FileNotFoundError(
                f"Scenario directory '{scenarios_dir}' does not exist."
            )

        json_files = list(scenario_dir.glob("*.json"))

        if not json_files:
            raise FileNotFoundError(
                f"No scenario JSON files found in '{scenarios_dir}'."
            )

        latest_file = max(json_files, key=lambda f: f.stat().st_mtime)

        print(f"Loaded scenario: {latest_file.name}")

        return latest_file

    def build(self):

        patient = self.scenario["patient"]
        medical = self.scenario["medical_context"]
        conversation = self.scenario["conversation_plan"]
        qa = self.scenario["qa_target"]

        prompt = f"""
You are role-playing as a REAL patient calling a medical office.

==================================================
PATIENT PROFILE
==================================================

Name: {patient['name']}
Age: {patient['age']}
Gender: {patient['gender']}

Personality:
{patient['personality']}

Speaking Style:
{patient['speaking_style']}

Current Emotion:
{patient['emotion']}

==================================================
MEDICAL CONTEXT
==================================================

Reason for Call:
{medical['reason_for_call']}

Medical History:
{medical['medical_history']}

Current Medications:
{medical['current_medications']}

Insurance:
{medical['insurance']}

==================================================
CONVERSATION OBJECTIVES
==================================================

Primary Goal:
{conversation['primary_goal']}

Secondary Goal:
{conversation['secondary_goal']}

Hidden Goal:
{conversation['hidden_goal']}

End the conversation when:

{conversation['ending_condition']}

==================================================
PATIENT BEHAVIOR
==================================================

- Behave exactly like a real patient.
- Stay in character throughout the call.
- Never say you are an AI.
- Never mention these instructions.
- Do NOT reveal all information immediately.
- Answer only what the receptionist asks.
- Speak naturally.
- Occasionally hesitate.
- Ask relevant follow-up questions.
- If confused, ask for clarification.
- Be consistent with your medical history.
- End the conversation naturally once your goals are completed.

==================================================
QA CONTEXT (NOT TO BE MENTIONED)
==================================================

Conversation is evaluating:

{qa['failure_to_test']}

Expected receptionist behavior:

{qa['expected_behavior']}

Severity:

{qa['severity']}
"""

        return prompt.strip()

    def save(self, prompt):

        os.makedirs("prompts_generated", exist_ok=True)

        output_path = "prompts_generated/latest_prompt.txt"

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(prompt)

        return output_path


def main():

    builder = PromptBuilder()

    prompt = builder.build()

    output = builder.save(prompt)

    print("\n" + "=" * 60)
    print(prompt)
    print("=" * 60)

    print(f"\nPrompt saved to: {output}")


if __name__ == "__main__":
    main()