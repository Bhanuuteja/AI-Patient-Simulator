import json
from pathlib import Path
from datetime import datetime


class ReportGenerator:

    def generate(
        self,
        scenario_path="data/scenarios",
        transcript_path="data/transcripts/latest.txt",
        evaluation_path="data/reports/latest.json",
    ):

        scenario = self._load_latest_scenario(scenario_path)
        transcript = self._load_transcript(transcript_path)
        evaluation = self._load_json(evaluation_path)

        report = self._build_markdown(
            scenario,
            transcript,
            evaluation,
        )

        output_dir = Path("data/reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = (
            output_dir /
            f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        )

        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)

        return filename

    def _load_latest_scenario(self, scenario_dir):

        scenario_dir = Path(scenario_dir)

        files = sorted(
            scenario_dir.glob("*.json"),
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )

        if not files:
            raise FileNotFoundError("No scenario found.")

        with open(files[0], "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_transcript(self, transcript_path):

        transcript_path = Path(transcript_path)

        if not transcript_path.exists():
            raise FileNotFoundError(transcript_path)

        return transcript_path.read_text(encoding="utf-8")

    def _load_json(self, json_path):

        json_path = Path(json_path)

        if not json_path.exists():
            raise FileNotFoundError(json_path)

        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_markdown(
        self,
        scenario,
        transcript,
        evaluation,
    ):

        patient = scenario["patient"]
        medical = scenario["medical_context"]
        plan = scenario["conversation_plan"]

        md = []

        md.append("# AI Patient Assessment Report\n")

        md.append(f"Generated: {datetime.now()}\n")

        md.append("---\n")

        md.append("## Patient Scenario\n")

        md.append(f"**Name:** {patient['name']}")
        md.append(f"**Age:** {patient['age']}")
        md.append(f"**Gender:** {patient['gender']}")
        md.append(f"**Emotion:** {patient['emotion']}")
        md.append(f"**Personality:** {patient['personality']}\n")

        md.append("### Medical Context\n")

        md.append(f"- Reason: {medical['reason_for_call']}")
        md.append(f"- Medical History: {medical['medical_history']}")
        md.append(f"- Medications: {medical['current_medications']}")
        md.append(f"- Insurance: {medical['insurance']}\n")

        md.append("### Conversation Goals\n")

        md.append(f"- Primary: {plan['primary_goal']}")
        md.append(f"- Secondary: {plan['secondary_goal']}")
        md.append(f"- Hidden: {plan['hidden_goal']}\n")

        md.append("---\n")

        md.append("## Transcript\n")

        md.append("```")
        md.append(transcript)
        md.append("```\n")

        md.append("---\n")

        md.append("## Evaluation\n")

        md.append(
            f"**Overall Score:** {evaluation.get('overall_score',0)}/10"
        )

        md.append(
            f"**Passed:** {evaluation.get('passed',False)}"
        )

        md.append(
            f"\n**Summary:** {evaluation.get('summary','')}\n"
        )

        md.append("### Bugs\n")

        bugs = evaluation.get("bugs", [])

        if not bugs:

            md.append("No issues detected.\n")

        else:

            for i, bug in enumerate(bugs, 1):

                md.append(f"#### {i}. {bug['severity']}")

                md.append(f"- Category: {bug['category']}")

                md.append(f"- Description: {bug['description']}")

                md.append(
                    f"- Recommendation: {bug['recommendation']}\n"
                )

        md.append("---\n")

        md.append("# End of Report\n")

        return "\n".join(md)


if __name__ == "__main__":

    generator = ReportGenerator()

    report = generator.generate()

    print(report)