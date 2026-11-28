"""
Subject registry, question-bank storage, admin auth and optional GitHub sync.

A *subject* (e.g. "Management") holds one or more *sets* (e.g. "KIDO-01").
Every question carries both fields:  {"subject": "...", "section": "<set>"}.
`section` is kept as the set name so quiz history in the database stays valid.

Files (next to this module):
  subjects.json   [{"name": "Management", "sets": ["Management"]}, ...]
  questions.json  [{"id", "subject", "section", "question", "options", "answer", "marks"}]

Streamlit Community Cloud has an ephemeral disk: anything the admin saves is
lost on the next reboot unless it is committed back to the repo. If the
GITHUB_TOKEN secret is set, every save is also committed to GitHub.
"""
import base64
import hmac
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUBJECTS_PATH = os.path.join(BASE_DIR, "subjects.json")
QUESTIONS_PATH = os.path.join(BASE_DIR, "questions.json")

DEFAULT_SUBJECTS = [
    {"name": "EVS", "sets": ["EVS"]},
    {"name": "EST", "sets": ["EST"]},
    {"name": "KIDO", "sets": ["KIDO-01", "KIDO-02", "KIDO-03", "KIDO-04", "KIDO-05"]},
    {"name": "Management", "sets": ["Management"]},
    {"name": "Emerging Trends", "sets": ["Emerging Trends"]},
]


# ── Secrets ───────────────────────────────────────────────────────────────────

def _secret(name, default=None):
    """Read from Streamlit secrets, then environment."""
    try:
        import streamlit as st
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return os.environ.get(name, default)


def admin_password_configured():
    return bool(_secret("ADMIN_PASSWORD"))


def check_admin_password(entered):
    expected = _secret("ADMIN_PASSWORD")
    if not expected or not entered:
        return False
    return hmac.compare_digest(entered.encode(), expected.encode())


# ── Subjects ──────────────────────────────────────────────────────────────────

def load_subjects():
    if not os.path.exists(SUBJECTS_PATH):
        return [dict(s, sets=list(s["sets"])) for s in DEFAULT_SUBJECTS]
    with open(SUBJECTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def set_to_subject_map(subjects):
    return {st: s["name"] for s in subjects for st in s["sets"]}


def validate_name(name, existing):
    """Return an error string, or None if the name is usable."""
    name = (name or "").strip()
    if not name:
        return "Name cannot be empty."
    if len(name) > 60:
        return "Name must be 60 characters or fewer."
    if name.lower() == "all":
        return "'All' is reserved."
    if name.lower() in {e.lower() for e in existing}:
        return f"'{name}' already exists."
    return None


def all_set_names(subjects):
    return [st for s in subjects for st in s["sets"]]


# ── Questions ─────────────────────────────────────────────────────────────────

def load_question_file():
    if not os.path.exists(QUESTIONS_PATH):
        return []
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def attach_subjects(questions, subjects):
    """Fill in `subject` for older questions that only have `section`."""
    mapping = set_to_subject_map(subjects)
    for q in questions:
        if not q.get("subject"):
            sec = q.get("section", "")
            q["subject"] = mapping.get(sec, sec or "Unassigned")
    return questions


def renumber(questions):
    for i, q in enumerate(questions, 1):
        q["id"] = i
    return questions


# ── Persistence ───────────────────────────────────────────────────────────────

def _write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def github_sync_configured():
    return bool(_secret("GITHUB_TOKEN"))


def _github_put(rel_path, content_bytes, message):
    import requests

    token = _secret("GITHUB_TOKEN")
    repo = _secret("GITHUB_REPO", "ajittgosavii/evsquiz")
    branch = _secret("GITHUB_BRANCH", "main")
    url = f"https://api.github.com/repos/{repo}/contents/{rel_path}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    r = requests.get(url, headers=headers, params={"ref": branch}, timeout=20)
    sha = r.json().get("sha") if r.status_code == 200 else None
    if r.status_code not in (200, 404):
        raise RuntimeError(f"GitHub read {rel_path} failed: HTTP {r.status_code}")

    body = {"message": message, "branch": branch,
            "content": base64.b64encode(content_bytes).decode()}
    if sha:
        body["sha"] = sha
    r = requests.put(url, headers=headers, json=body, timeout=30)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"GitHub write {rel_path} failed: HTTP {r.status_code} {r.text[:200]}")


def save_bank(subjects=None, questions=None, message="Update question bank"):
    """
    Save subjects and/or questions locally, and commit them to GitHub when
    GITHUB_TOKEN is configured. Returns (ok, note) describing the GitHub sync.
    """
    written = []
    if subjects is not None:
        _write_json(SUBJECTS_PATH, subjects)
        written.append("subjects.json")
    if questions is not None:
        _write_json(QUESTIONS_PATH, questions)
        written.append("questions.json")

    if not github_sync_configured():
        return True, "Saved on this server only (GitHub sync not configured)."

    try:
        for rel in written:
            with open(os.path.join(BASE_DIR, rel), "rb") as f:
                _github_put(rel, f.read(), f"{message} [admin]")
        return True, "Saved and committed to GitHub."
    except Exception as e:  # keep the local save; tell the admin the sync failed
        return False, f"Saved on this server, but the GitHub commit failed: {e}"
