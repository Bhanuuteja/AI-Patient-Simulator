from pathlib import Path
import json
import threading

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from app.assessment import Assessment
from app.pipeline.scenario_generator import ScenarioGenerator

router = APIRouter()


# -----------------------------------------------------
# Health
# -----------------------------------------------------

@router.get("/health")
def health():
    return {
        "status": "healthy"
    }


# -----------------------------------------------------
# Latest Scenario
# -----------------------------------------------------

@router.get("/scenario/latest")
def latest_scenario():

    scenario_dir = Path("data/scenarios")

    files = sorted(
        scenario_dir.glob("*.json"),
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    if not files:
        raise HTTPException(404, "No scenarios found")

    with open(files[0], "r", encoding="utf-8") as f:
        return json.load(f)


# -----------------------------------------------------
# Generate Scenario
# -----------------------------------------------------

@router.post("/scenario")
def generate_scenario():

    generator = ScenarioGenerator()

    scenario, path = generator.generate_and_save()

    return {
        "success": True,
        "file": str(path),
        "scenario": scenario,
    }


# -----------------------------------------------------
# Latest Transcript
# -----------------------------------------------------

@router.get(
    "/transcript/latest",
    response_class=PlainTextResponse,
)
def latest_transcript():

    transcript = Path("data/transcripts/latest.txt")

    if not transcript.exists():
        return ""

    return transcript.read_text(encoding="utf-8")


# -----------------------------------------------------
# Latest Report
# -----------------------------------------------------

@router.get("/report/latest")
def latest_report():

    report_dir = Path("data/reports")

    files = sorted(
        report_dir.glob("*.json"),
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    if not files:
        raise HTTPException(404, "No reports found")

    with open(files[0], "r", encoding="utf-8") as f:
        return json.load(f)


# -----------------------------------------------------
# Calls
# -----------------------------------------------------

@router.get("/calls")
def calls():

    call_dir = Path("data/calls")

    if not call_dir.exists():
        return []

    results = []

    for folder in sorted(
        call_dir.iterdir(),
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    ):

        if folder.is_dir():

            results.append(
                {
                    "name": folder.name,
                    "date": folder.stat().st_mtime,
                }
            )

    return results


# -----------------------------------------------------
# Assessment Status
# -----------------------------------------------------

assessment_running = False


@router.get("/status")
def status():

    return {
        "running": assessment_running
    }


# -----------------------------------------------------
# Start Assessment
# -----------------------------------------------------

@router.post("/assessment/start")
def start_assessment():

    global assessment_running

    if assessment_running:

        return {
            "success": False,
            "message": "Assessment already running",
        }

    def run():

        global assessment_running

        assessment_running = True

        try:
            Assessment().run()
        finally:
            assessment_running = False

    threading.Thread(
        target=run,
        daemon=True,
    ).start()

    return {
        "success": True
    }