# Quiz Engine

A Streamlit-based interactive quiz/test engine. Subjects: EVS, EST, KIDO, Management (930 questions) and Emerging Trends, plus any subject an admin adds.

## Features

- **1,100+ MCQ Questions** across several subjects, each subject split into one or more sets
- **Practice Mode** - See answers after each question with instant feedback
- **Test Mode** - Submit all answers and review at the end
- **Configurable** - Choose subject and set, number of questions, difficulty, and shuffle options
- **Score Tracking** - Real-time score, timer, and detailed results
- **Question Navigator** - Jump between questions in test mode
- **Responsive Design** - Works on desktop and mobile

## Live Demo

Deploy on Streamlit Cloud: Connect this repo and set `app.py` as the main file.

## Local Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Admin: subjects and PDF upload

The **Admin** page (sidebar) is password-protected. Set these secrets
(Streamlit Cloud: App settings → Secrets; locally: `.streamlit/secrets.toml`, which is gitignored):

```toml
ADMIN_PASSWORD = "choose-a-password"     # required to open the Admin page
GITHUB_TOKEN   = "github_pat_..."        # optional: commit every admin change back to this repo
# GITHUB_REPO = "ajittgosavii/evsquiz"   # defaults shown
# GITHUB_BRANCH = "main"
```

Admin tabs:
- **Subjects**: add a subject (optionally with several sets), add/remove sets, delete a subject.
- **Upload PDF**: pick a subject and set, upload a PDF, review what was parsed and skipped, then add to or replace that set.
- **Question Bank**: counts per set, delete a set's questions, download `questions.json`.

Streamlit Cloud's disk is reset on every reboot, so admin changes only last if `GITHUB_TOKEN`
is set (a fine-grained token with *Contents: read and write* on this repo). Otherwise, download
`questions.json` from the Question Bank tab and commit it yourself.

The PDF parser handles numbered questions with A–D options and an `Answer:` line, including the
two-column table layout (number/label column + text column). Questions that refer to a figure
missing from the PDF text are skipped and listed. Scanned PDFs fall back to OCR.

## Question Format

Subjects and their sets live in `subjects.json`. `section` is the set name. Each question in `questions.json` follows this structure:
```json
{
  "id": 1,
  "subject": "Management",
  "section": "Management",
  "question": "Question text here?",
  "options": {
    "A": "Option A",
    "B": "Option B",
    "C": "Option C",
    "D": "Option D"
  },
  "answer": "A",
  "marks": 1
}
```

## Topics Covered

- Natural Resources & Conservation
- Pollution (Air, Water, Soil, Noise)
- Ecosystem & Biodiversity
- Climate Change & Global Warming
- Environmental Laws & Acts
- Sustainable Development
- Waste Management & Recycling
- Renewable & Non-Renewable Energy
