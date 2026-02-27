#!/usr/bin/env python
import sys
import warnings
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from docs_drafter.flow import DocsDrafterFlow
from docs_drafter.utils.docx_reader import extract_text_from_docx

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Directory where the user places their resume and JD files
RESOURCES_DIR = Path(__file__).resolve().parents[2] / "resources"


def _read_resource(filename: str) -> str:
    """Read a text file from the resources/ directory."""
    filepath = RESOURCES_DIR / filename
    if not filepath.exists():
        raise FileNotFoundError(
            f"Required file not found: {filepath}\n"
            f"Please create '{filename}' inside the resources/ folder."
        )
    return filepath.read_text(encoding="utf-8")


def _read_docx_resource(filename: str) -> str:
    """Read a .docx file from the resources/ directory."""
    filepath = RESOURCES_DIR / filename
    if not filepath.exists():
        raise FileNotFoundError(
            f"Required file not found: {filepath}\n"
            f"Please create '{filename}' inside the resources/ folder."
        )
    return extract_text_from_docx(str(filepath))


def run():
    """
    Run the docs drafter pipeline using CrewAI Flow.
    """
    original_resume = _read_docx_resource("Resume.docx")
    job_description = _read_resource("job_description.txt")

    if not original_resume or not original_resume.strip():
        raise ValueError("Resume data is empty. Please ensure 'Resume.docx' has content.")
    
    if not job_description or not job_description.strip():
        raise ValueError("Job description data is empty. Please ensure 'job_description.txt' has content.")

    try:
        flow = DocsDrafterFlow()
        result = flow.kickoff(inputs={
            "original_resume": original_resume,
            "job_description": job_description,
            "today_date": datetime.now().strftime("%d %B %Y"),
        })
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the pipeline: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        DocsDrafter().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        DocsDrafter().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }

    try:
        DocsDrafter().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "topic": "",
        "current_year": ""
    }

    try:
        result = DocsDrafter().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
