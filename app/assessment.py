import time
from pathlib import Path

from app.pipeline.scenario_generator import ScenarioGenerator
from app.telephony.telnyx_client import TelnyxClient
from app.evaluation.evaluator import Evaluator
from app.evaluation.report_generator import ReportGenerator


class Assessment:

    def __init__(self):

        self.generator = ScenarioGenerator()
        self.telnyx = TelnyxClient()
        self.evaluator = Evaluator()
        self.report_generator = ReportGenerator()

    # --------------------------------------------------------

    def generate_scenario(self):

        print("\n" + "=" * 70)
        print("STEP 1 : GENERATING SCENARIO")
        print("=" * 70)

        scenario, path = self.generator.generate_and_save()

        print(f"✓ Scenario Saved : {path}")

        return path

    # --------------------------------------------------------

    def place_call(self):

        print("\n" + "=" * 70)
        print("STEP 2 : CALLING ATHENA")
        print("=" * 70)

        response = self.telnyx.make_call()

        print("✓ Call Started")

        return response

    # --------------------------------------------------------

    def wait_for_call(self):

        print("\n" + "=" * 70)
        print("STEP 3 : WAITING FOR CALL TO FINISH")
        print("=" * 70)

        print("Complete the phone conversation...")

        calls_dir = Path("data/calls")
        calls_dir.mkdir(parents=True, exist_ok=True)

        existing = {
            f.parent.name
            for f in calls_dir.glob("*/conversation.wav")
        }

        while True:

            current = {
                f.parent.name
                for f in calls_dir.glob("*/conversation.wav")
            }

            new_files = current - existing

            if new_files:

                latest = max(
                    calls_dir.glob("*/conversation.wav"),
                    key=lambda f: f.stat().st_mtime,
                )

                print(f"\n✓ Recording Saved : {latest}")

                return latest

            time.sleep(2)

    # --------------------------------------------------------

    def evaluate(self):

        print("\n" + "=" * 70)
        print("STEP 4 : EVALUATING")
        print("=" * 70)

        transcript = "data/transcripts/latest.txt"

        result = self.evaluator.evaluate(
            transcript
        )

        json_path = self.evaluator.save(result)

        print(f"✓ Evaluation Saved : {json_path}")

        return json_path

    # --------------------------------------------------------

    def generate_report(self):

        print("\n" + "=" * 70)
        print("STEP 5 : GENERATING REPORT")
        print("=" * 70)

        report = self.report_generator.generate()

        print(f"✓ Report Saved : {report}")

        return report

    # --------------------------------------------------------

    def run(self):

        print("\n")
        print("=" * 80)
        print(" AI PATIENT ASSESSMENT ")
        print("=" * 80)

        self.generate_scenario()

        self.place_call()

        self.wait_for_call()

        self.evaluate()

        self.generate_report()

        print("\n")
        print("=" * 80)
        print("ASSESSMENT COMPLETE")
        print("=" * 80)


if __name__ == "__main__":

    Assessment().run()