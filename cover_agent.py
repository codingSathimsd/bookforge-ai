"""
Cover Agent - VisionX BookForge AI
Runs daily at 9 AM. Reads today's generation log,
creates KDP-compliant covers for all books using Pillow (free).
"""

import json
import os
import glob
import datetime
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.cover_generator import create_cover

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

def run_cover_agent():
    print(f"[Cover] Running cover design — {TODAY}")

    # Find today's generation log
    log_path = f"books/drafts/generation_log_{TODAY}.json"
    if not os.path.exists(log_path):
        # Try to find any recent log
        logs = sorted(glob.glob("books/drafts/generation_log_*.json"), reverse=True)
        if not logs:
            print("[Cover] ❌ No generation log found. Run content_agent first.")
            return
        log_path = logs[0]
        print(f"[Cover] ⚠️ Using most recent log: {log_path}")

    with open(log_path) as f:
        log = json.load(f)

    books = log.get("books", [])
    covers_created = []

    for book in books:
        try:
            book_id = book["book_id"]
            brand = book["brand"]
            title = book["title"]
            book_type = book["book_type"]

            # Load metadata for subtitle
            meta_path = f"books/drafts/{book_id}_metadata.json"
            subtitle = ""
            author = CONFIG["brands"][brand]["pen_name"]
            if os.path.exists(meta_path):
                with open(meta_path) as mf:
                    meta = json.load(mf)
                subtitle = meta.get("subtitle", "")[:80]
                author = meta.get("author", author)

            print(f"[Cover] 🎨 Creating cover for: {title}")
            cover_path = create_cover(book_id, title, author, brand, book_type, subtitle)

            # Update book log with cover path
            book["cover_path"] = cover_path
            book["cover_status"] = "ready"
            covers_created.append(book_id)

        except Exception as e:
            print(f"[Cover] ❌ Error creating cover for {book.get('title', 'unknown')}: {e}")
            book["cover_status"] = "failed"

    # Save updated log
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)

    # Update brain
    BRAIN["cover_styles_that_sell"].append(f"{TODAY}: Created {len(covers_created)} covers")
    BRAIN["cover_styles_that_sell"] = BRAIN["cover_styles_that_sell"][-20:]
    BRAIN["agent_skill_levels"]["cover_agent"] = min(10, BRAIN["agent_skill_levels"]["cover_agent"] + 0.05)
    BRAIN["last_updated"] = TODAY
    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["cover_agent"]["xp"] += len(covers_created) * 3
    skills["agents"]["cover_agent"]["improvements"].append(f"{TODAY}: Designed {len(covers_created)} covers")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"[Cover] ✅ Total covers created: {len(covers_created)}")
    return covers_created

if __name__ == "__main__":
    run_cover_agent()
