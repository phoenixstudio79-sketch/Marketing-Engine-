import hashlib
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def _rotation_day(config):
    start = date.fromisoformat(config.get("content_rotation_start", "2026-12-09"))
    return max(0, (date.today() - start).days)

def build_drafts(config, content, keywords, count=5):
    day = _rotation_day(config)
    question_bank = content.get("question_bank", {})
    puzzle_bank = content.get("puzzle_bank", {})
    questions = question_bank.get("questions", [])
    puzzles = puzzle_bank.get("puzzles", [])

    # DailyCulture mix: three quiz ideas and two Word Builder ideas.
    quiz_count = min(3, count)
    word_count = max(0, count - quiz_count)
    candidates = []

    for offset in range(quiz_count):
        if not questions:
            break
        q = questions[(day * 3 + offset) % len(questions)]
        question = q.get("question", "").strip()
        if not question:
            continue
        options = q.get("options", [])
        category = q.get("category", "General Knowledge")
        prompt = question
        if options:
            prompt += "\n" + "  •  ".join(str(x) for x in options)
        candidates.append({
            "source_id": str(q.get("id", "")), "kind": "quiz",
            "title": question, "description": f"Test your knowledge: {question}",
            "overlay": "DAILY QUIZ", "category": category,
            "difficulty": q.get("difficulty", "")
        })

    for offset in range(word_count):
        if not puzzles:
            break
        puzzle = puzzles[(day * 2 + offset) % len(puzzles)]
        letters = puzzle.get("letters", [])
        if not letters:
            continue
        letter_text = "  ".join(str(letter) for letter in letters)
        candidates.append({
            "source_id": str(puzzle.get("id", "")), "kind": "word_builder",
            "title": f"Build words from: {letter_text}",
            "description": "How many words can you build from these seven letters? Try the Word Builder challenge.",
            "overlay": "WORD BUILDER", "letters": letters
        })

    primary = keywords.get("primary", [])
    secondary = keywords.get("secondary", [])
    drafts = []
    for item in candidates[:count]:
        fingerprint = hashlib.sha256(
            (item["kind"] + "|" + item["source_id"] + "|" + item["title"]).encode("utf-8")
        ).hexdigest()
        terms = primary[:2] + secondary[:2]
        description = item["description"]
        if terms:
            description += " Explore " + ", ".join(terms) + "."
        drafts.append({
            **item, "id": fingerprint[:16],
            "pin_title": item["title"][:100],
            "pin_description": description[:800],
            "destination_url": config.get("destination_url", ""),
            "keywords": terms,
            "image_path": f"output/{config['project_id']}/{fingerprint[:16]}.png"
        })
    return drafts

def save_drafts(project_id, drafts):
    folder = ROOT / "output" / project_id
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "drafts.json"
    target.write_text(json.dumps(drafts, ensure_ascii=False, indent=2), encoding="utf-8")
    return target
