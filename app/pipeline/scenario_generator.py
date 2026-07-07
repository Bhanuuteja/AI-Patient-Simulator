import json
import random
from pathlib import Path
from datetime import datetime

from groq import Groq

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.llm.prompts import SCENARIO_PROMPT


class ScenarioGenerator:

    SCENARIO_TYPES = [
        "appointment scheduling",
        "appointment rescheduling",
        "appointment cancellation",
        "medication refill",
        "prescription side effects",
        "insurance verification",
        "office hours",
        "clinic location",
        "billing question",
        "medical records request",
        "referral request",
        "lab results",
        "post surgery follow-up",
        "physical therapy question",
        "prior authorization",
        "pre-operative instructions",
        "new patient registration",
        "urgent symptoms",
        "caregiver calling for patient",
        "language barrier",
        "hard of hearing caller",
        "confused elderly patient",
        "multiple questions in one call",
        "interrupted conversation",
        "edge case"
    ]

    def __init__(self):

        self.client = Groq(
            api_key=GROQ_API_KEY
        )

        self.output_dir = Path("data/scenarios")
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def generate(self):

        scenario_type = random.choice(
            self.SCENARIO_TYPES
        )

        print(f"\nScenario Type: {scenario_type}")

        response = self.client.chat.completions.create(
            model=GROQ_MODEL,
            temperature=1.0,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        SCENARIO_PROMPT
                        + f"""

Generate ONLY this scenario type:

{scenario_type}

Do not generate lab results unless the
scenario type is lab results.

The conversation must revolve around this
scenario.

Include

"scenario_type": "{scenario_type}"

inside the JSON.
"""
                    ),
                }
            ],
        )

        scenario = json.loads(
            response.choices[0].message.content
        )

        return scenario

    def save(self, scenario):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filepath = (
            self.output_dir /
            f"{timestamp}.json"
        )

        with open(
            filepath,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                scenario,
                f,
                indent=4,
                ensure_ascii=False,
            )

        return filepath

    def generate_and_save(self):

        scenario = self.generate()

        path = self.save(scenario)

        return scenario, path


def main():

    print("=" * 60)
    print("GENERATING PATIENT SCENARIO")
    print("=" * 60)

    generator = ScenarioGenerator()

    try:

        scenario, path = generator.generate_and_save()

        print("\n✓ Scenario generated successfully\n")

        print(json.dumps(
            scenario,
            indent=4,
            ensure_ascii=False,
        ))

        print("\n" + "=" * 60)
        print(f"Saved to: {path}")
        print("=" * 60)

    except Exception as e:

        print("\nScenario generation failed.")
        print(e)


if __name__ == "__main__":
    main()