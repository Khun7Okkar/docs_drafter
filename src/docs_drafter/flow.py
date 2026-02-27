"""
DocsDrafter Flow — Orchestrates the resume & cover-letter pipeline
with router-based revision loops.
"""

from pathlib import Path

from crewai.flow.flow import Flow, listen, router, start
from pydantic import BaseModel

from docs_drafter.crew import DocsDrafter

# ── Constants ──────────────────────────────────────────────
MAX_REVISIONS = 3
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "output"


# ── Flow State ─────────────────────────────────────────────
class PipelineState(BaseModel):
    """Tracks every artefact through the pipeline."""
    original_resume: str = ""
    job_description: str = ""
    today_date: str = ""
    tailored_resume: str = ""
    resume_feedback: str = ""
    resume_revision_count: int = 0
    cover_letter: str = ""
    cover_letter_feedback: str = ""
    cl_revision_count: int = 0


# ── Flow ───────────────────────────────────────────────────
class DocsDrafterFlow(Flow[PipelineState]):
    """
    Event-driven flow:
      draft resume → audit → (revise loop) → draft cover letter → audit → (revise loop) → save

    Revision loops use an internal while-loop to keep things simple
    and avoid complex dual-path routing.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._crew_factory = DocsDrafter()

    # ────────────────── RESUME PHASE ──────────────────────

    @start()
    def draft_resume(self):
        """Initial resume drafting."""
        print("\n" + "=" * 60)
        print("📝  PHASE 1: Drafting tailored resume …")
        print("=" * 60 + "\n")

        crew = self._crew_factory.resume_writing_crew()
        result = crew.kickoff(inputs={
            "original_resume": self.state.original_resume,
            "job_description": self.state.job_description,
        })
        self.state.tailored_resume = result.raw
        return self.state.tailored_resume

    @listen(draft_resume)
    def audit_and_revise_resume(self, _draft):
        """
        Audit the resume. If revision needed, loop internally:
        revise → re-audit → check → repeat (max 3 cycles).
        Returns the final approved/auto-approved resume.
        """
        while True:
            # ── Audit ──
            label = "Re-auditing revised" if self.state.resume_revision_count > 0 else "Auditing"
            print("\n" + "=" * 60)
            print(f"🔍  {label} resume …")
            print("=" * 60 + "\n")

            crew = self._crew_factory.resume_audit_crew()
            result = crew.kickoff(inputs={
                "original_resume": self.state.original_resume,
                "job_description": self.state.job_description,
                "tailored_resume": self.state.tailored_resume,
            })
            self.state.resume_feedback = result.raw

            verdict = _parse_verdict(result.raw)
            if verdict == "APPROVED":
                print("\n✅  Resume APPROVED\n")
                return self.state.tailored_resume

            # ── Check revision cap ──
            if self.state.resume_revision_count >= MAX_REVISIONS:
                print(f"\n⚠️  Max resume revisions ({MAX_REVISIONS}) reached — auto-approving\n")
                return self.state.tailored_resume

            # ── Revise ──
            self.state.resume_revision_count += 1
            print(f"\n🔄  Resume REVISION NEEDED (revision #{self.state.resume_revision_count}/{MAX_REVISIONS})")
            print("=" * 60 + "\n")

            rev_crew = self._crew_factory.resume_revision_crew()
            rev_result = rev_crew.kickoff(inputs={
                "original_resume": self.state.original_resume,
                "job_description": self.state.job_description,
                "tailored_resume": self.state.tailored_resume,
                "resume_feedback": self.state.resume_feedback,
            })
            self.state.tailored_resume = rev_result.raw
            # Loop back to audit the revised version

    # ────────────────── COVER LETTER PHASE ────────────────

    @listen(audit_and_revise_resume)
    def draft_cover_letter(self, _approved_resume):
        """Draft cover letter using the approved resume."""
        print("\n" + "=" * 60)
        print("📝  PHASE 2: Drafting cover letter …")
        print("=" * 60 + "\n")

        crew = self._crew_factory.cover_letter_writing_crew()
        result = crew.kickoff(inputs={
            "tailored_resume": self.state.tailored_resume,
            "job_description": self.state.job_description,
            "today_date": self.state.today_date,
        })
        self.state.cover_letter = result.raw
        return self.state.cover_letter

    @listen(draft_cover_letter)
    def audit_and_revise_cover_letter(self, _draft):
        """
        Audit the cover letter. If revision needed, loop internally:
        revise → re-audit → check → repeat (max 3 cycles).
        Returns the final approved/auto-approved cover letter.
        """
        while True:
            # ── Audit ──
            label = "Re-auditing revised" if self.state.cl_revision_count > 0 else "Auditing"
            print("\n" + "=" * 60)
            print(f"🔍  {label} cover letter …")
            print("=" * 60 + "\n")

            crew = self._crew_factory.cover_letter_audit_crew()
            result = crew.kickoff(inputs={
                "job_description": self.state.job_description,
                "cover_letter": self.state.cover_letter,
            })
            self.state.cover_letter_feedback = result.raw

            verdict = _parse_verdict(result.raw)
            if verdict == "APPROVED":
                print("\n✅  Cover letter APPROVED\n")
                return self.state.cover_letter

            # ── Check revision cap ──
            if self.state.cl_revision_count >= MAX_REVISIONS:
                print(f"\n⚠️  Max cover-letter revisions ({MAX_REVISIONS}) reached — auto-approving\n")
                return self.state.cover_letter

            # ── Revise ──
            self.state.cl_revision_count += 1
            print(f"\n🔄  Cover letter REVISION NEEDED (revision #{self.state.cl_revision_count}/{MAX_REVISIONS})")
            print("=" * 60 + "\n")

            rev_crew = self._crew_factory.cover_letter_revision_crew()
            rev_result = rev_crew.kickoff(inputs={
                "tailored_resume": self.state.tailored_resume,
                "job_description": self.state.job_description,
                "cover_letter": self.state.cover_letter,
                "cover_letter_feedback": self.state.cover_letter_feedback,
                "today_date": self.state.today_date,
            })
            self.state.cover_letter = rev_result.raw
            # Loop back to audit the revised version

    # ────────────────── FINAL OUTPUT ──────────────────────

    @listen(audit_and_revise_cover_letter)
    def save_final_output(self, _approved_cover_letter):
        """Write final documents to the output directory."""
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        resume_path = OUTPUT_DIR / "tailored_resume.md"
        cover_letter_path = OUTPUT_DIR / "cover_letter.md"

        resume_path.write_text(self.state.tailored_resume, encoding="utf-8")
        cover_letter_path.write_text(self.state.cover_letter, encoding="utf-8")

        print("\n" + "=" * 60)
        print("🎉  PIPELINE COMPLETE!")
        print("=" * 60)
        print(f"  📄  Resume:       {resume_path}")
        print(f"  📄  Cover Letter: {cover_letter_path}")
        print(f"  🔄  Resume revisions:       {self.state.resume_revision_count}")
        print(f"  🔄  Cover letter revisions: {self.state.cl_revision_count}")
        print("=" * 60 + "\n")

        return {
            "resume_path": str(resume_path),
            "cover_letter_path": str(cover_letter_path),
        }


# ── Helpers ────────────────────────────────────────────────

def _parse_verdict(audit_text: str) -> str:
    """
    Extract APPROVED or REVISION NEEDED from the auditor output.
    Looks for 'VERDICT: APPROVED' or 'VERDICT: REVISION NEEDED'.
    Falls back to searching for the keywords in the full text.
    """
    text = audit_text.upper()

    # Try structured format first (scan from bottom up)
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("VERDICT:"):
            if "APPROVED" in line and "REVISION" not in line:
                return "APPROVED"
            if "REVISION" in line:
                return "REVISION NEEDED"

    # Fallback: search for keywords anywhere
    if "REVISION NEEDED" in text:
        return "REVISION NEEDED"
    if "APPROVED" in text:
        return "APPROVED"

    # Default to revision needed if we can't parse
    print("⚠️  Could not parse verdict from audit output — defaulting to REVISION NEEDED")
    return "REVISION NEEDED"
