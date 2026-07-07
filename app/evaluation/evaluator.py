import json
from pathlib import Path
from datetime import datetime

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY


class Evaluator:

    def __init__(self):

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model="llama-3.3-70b-versatile",
            temperature=0,
        )

    def _load_latest_scenario(self):

        scenario_dir = Path("data/scenarios")

        files = sorted(
            scenario_dir.glob("*.json"),
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )

        if not files:
            raise FileNotFoundError("No scenario found.")

        with open(files[0], "r", encoding="utf-8") as f:
            return json.load(f)

    def evaluate(self, transcript_path):

        transcript_path = Path(transcript_path)

        if not transcript_path.exists():
            raise FileNotFoundError(transcript_path)

        with open(transcript_path, "r", encoding="utf-8") as f:
            transcript = f.read()

        scenario = self._load_latest_scenario()

        system_prompt = """
You are an expert QA evaluator for healthcare phone conversations.

Your job is to evaluate whether the receptionist handled the patient correctly.

Return ONLY valid JSON.

JSON format:

{
  "overall_score": 0-10,
  "passed": true,
  "summary": "...",
  "bugs": [
    {
      "severity": "Low | Medium | High | Critical",
      "category": "...",
      "description": "...",
      "recommendation": "..."
    }
  ]
}
"""

        user_prompt = f"""
PATIENT SCENARIO

{json.dumps(scenario, indent=2)}

==================================================

CALL TRANSCRIPT

{transcript}

==================================================

Evaluate this call.

Consider:

- Did the receptionist understand the request?
- Was identity verified?
- Were questions answered?
- Was the patient transferred correctly?
- Was the call ended too early?
- Did the receptionist hallucinate?
- Did they provide incorrect medical advice?
- Was empathy shown?
- Did they satisfy the patient's primary goal?
- Did they satisfy the secondary goal?

Return ONLY JSON.
"""

        response = self.llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )

        result = response.content.strip()

        try:
            return self._parse_json_result(result)
        except Exception:
            return {
                "overall_score": 0,
                "passed": False,
                "summary": "Evaluator returned invalid JSON.",
                "bugs": [
                    {
                        "severity": "Critical",
                        "category": "Evaluator",
                        "description": result,
                        "recommendation": "Fix evaluator prompt."
                    }
                ]
            }

    def _parse_json_result(self, result: str):

        cleaned = result.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
            cleaned = cleaned.strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            start = cleaned.find("{")
            end = cleaned.rfind("}")

            if start == -1 or end == -1 or end <= start:
                raise

            return json.loads(cleaned[start:end + 1])

    def save(self, evaluation):

        output_dir = Path("data/reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / "latest.json"
        timestamped_file = output_dir / f"evaluation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(evaluation, f, indent=4)

        with open(timestamped_file, "w", encoding="utf-8") as f:
            json.dump(evaluation, f, indent=4)

        return timestamped_file


if __name__ == "__main__":

    evaluator = Evaluator()

    result = evaluator.evaluate(
        "data/transcripts/latest.txt"
    )

    print(json.dumps(result, indent=4))

    path = evaluator.save(result)

    print(f"\nSaved: {path}")