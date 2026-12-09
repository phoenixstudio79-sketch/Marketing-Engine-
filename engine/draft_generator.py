import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def build_drafts(config, content, keywords, count=5):
    candidates = []
    for q in content.get("quiz_topics", []):
        question, answer = q.get("question", "").strip(), q.get("answer", "").strip()
        if question and answer:
            candidates.append({"source_id":q.get("id",""),"kind":"quiz","title":question,
                "description":f"{question} Answer: {answer}. {q.get('fact','')}".strip(),"overlay":"DAILY QUIZ"})
    for p in content.get("word_builder", []):
        if p.get("letters"):
            candidates.append({"source_id":p.get("id",""),"kind":"word_builder",
                "title":"Can you build words from these letters?",
                "description":"Try this quick word challenge and discover more daily brain games.",
                "overlay":"WORD BUILDER"})
    result, seen = [], set()
    for item in candidates:
        key = hashlib.sha256((item["kind"]+"|"+item["source_id"]+"|"+item["title"]).encode()).hexdigest()
        if key in seen: continue
        seen.add(key)
        terms = keywords.get("primary",[])[:2] + keywords.get("secondary",[])[:2]
        description = item["description"]
        if terms: description += " Explore " + ", ".join(terms) + "."
        result.append({**item,"id":key[:16],"pin_title":item["title"][:100],
            "pin_description":description[:800],"destination_url":config.get("destination_url",""),
            "keywords":terms,"image_path":f"output/{config['project_id']}/{key[:16]}.png"})
        if len(result) >= count: break
    return result

def save_drafts(project_id, drafts):
    folder = ROOT / "output" / project_id
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "drafts.json"
    target.write_text(json.dumps(drafts,ensure_ascii=False,indent=2),encoding="utf-8")
    return target
