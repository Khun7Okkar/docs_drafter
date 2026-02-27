# DocsDrafter

A multi-agent AI pipeline that generates tailored resumes and cover letters from your existing resume and a target job description. Built with [CrewAI](https://crewai.com) and powered by OpenRouter.

## How It Works

DocsDrafter uses a **flow-based pipeline** with specialised AI agents:

1. **Resume Tailoring** — A Resume Strategist rewrites your resume to align with the job description using strong action verbs, STAR-method bullets, and ATS-optimised keywords. Nothing is fabricated — every claim traces back to your original resume.
2. **Resume Audit & Revision** — A Quality Auditor checks for hallucinations, inflated claims, and missing keywords. If issues are found, the resume is revised and re-audited (up to 3 cycles).
3. **Cover Letter Drafting** — A Cover Letter Specialist drafts a concise, professional letter mapping your top qualifications to the company's core requirements. No storytelling, no clichés.
4. **Cover Letter Audit & Revision** — A Cover Letter Editor audits for tone, word count, JD alignment, and generic filler. Revisions loop until approved (up to 3 cycles).

### Output Format

- **Resume** (`output/tailored_resume.md`) — Structured Markdown with H1 name, HTML contact table, H2 section headers, H3 company/education entries with float-right dates, bold positions, and bullet-point responsibilities.
- **Cover Letter** (`output/cover_letter.md`) — Formal letter layout in Markdown: applicant header, today's date, hiring manager block, subject line ("Re: Application for …"), body paragraphs, and "Yours sincerely" sign-off.

## Installation

Requires **Python ≥3.10 <3.14** and [UV](https://docs.astral.sh/uv/).

```bash
pip install uv
```

Install dependencies:

```bash
crewai install
```

## Configuration

1. Copy `.env.example` to `.env` (or edit the existing `.env`) and set your API key:
   ```
   OPENROUTER_API_KEY=your-key-here
   OPENAI_MODEL_NAME=openrouter/your-model
   ```
2. Place your resume as `resources/Resume.docx`.
3. Paste the target job description into `resources/job_description.txt`.

### Customising Agents & Tasks

| File | Purpose |
|------|---------|
| `src/docs_drafter/config/agents.yaml` | Agent roles, goals, and backstories |
| `src/docs_drafter/config/tasks.yaml` | Task descriptions, formatting rules, and expected outputs |
| `src/docs_drafter/crew.py` | Agent/crew wiring and mini-crew factories |
| `src/docs_drafter/flow.py` | Pipeline orchestration (draft → audit → revise loops) |
| `src/docs_drafter/main.py` | Entry point — reads inputs and kicks off the flow |

## Running

```bash
uv run docs_drafter
```

Output files are saved to the `output/` directory:
- `tailored_resume.md`
- `cover_letter.md`

## Project Structure

```
docs_drafter/
├── resources/              # Your input files
│   ├── Resume.docx
│   └── job_description.txt
├── output/                 # Generated documents
│   ├── tailored_resume.md
│   └── cover_letter.md
├── src/docs_drafter/
│   ├── config/
│   │   ├── agents.yaml     # Agent definitions
│   │   └── tasks.yaml      # Task definitions & formatting rules
│   ├── crew.py             # CrewAI agent/crew setup
│   ├── flow.py             # Pipeline flow orchestration
│   ├── main.py             # CLI entry point
│   ├── tools/              # Custom tools
│   └── utils/              # Helpers (e.g. docx reader)
├── .env                    # API keys
└── pyproject.toml
```
