"""
Publisher Agent - VisionX BookForge AI
Runs daily at 10 AM. Reads today's draft books,
generates PDF + EPUB, updates Google Sheets.
"""

import json
import os
import glob
import datetime
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.pdf_generator import create_pdf
from utils.epub_generator import create_epub

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

EPUB_TYPES = {"kids_story", "nonfiction", "class_book"}
PDF_ONLY_TYPES = {"coloring_book", "notebook", "journal", "activity_book"}

def run_publisher_agent():
    print(f"[Publisher] Running book publishing — {TODAY}")

    log_path = f"books/drafts/generation_log_{TODAY}.json"
    if not os.path.exists(log_path):
        logs = sorted(glob.glob("books/drafts/generation_log_*.json"), reverse=True)
        if not logs:
            print("[Publisher] ❌ No generation log found.")
            return []
        log_path = logs[0]

    with open(log_path) as f:
        log = json.load(f)

    books = log.get("books", [])
    published = []

    for book in books:
        try:
            book_id = book["book_id"]
            book_type = book["book_type"]
            brand = book["brand"]
            title = book["title"]

            # Load metadata
            meta_path = f"books/drafts/{book_id}_metadata.json"
            content_path = f"books/drafts/{book_id}_content.txt"
            cover_path = book.get("cover_path", "")

            if not os.path.exists(content_path):
                print(f"[Publisher] ⚠️ Missing content for {book_id}")
                continue

            with open(meta_path) as mf:
                meta = json.load(mf)

            with open(content_path, encoding="utf-8") as cf:
                raw = cf.read()
                # Strip header lines
                content_lines = raw.split("\n")
                content_start = 0
                for i, line in enumerate(content_lines):
                    if line.strip() == "=" * 60:
                        content_start = i + 2
                        break
                content_text = "\n".join(content_lines[content_start:])

            author = meta.get("author", CONFIG["brands"][brand]["pen_name"])
            subtitle = meta.get("subtitle", "")

            pdf_path = None
            epub_path = None

            print(f"[Publisher] 📦 Publishing: {title}")

            # Generate PDF
            try:
                pdf_path = create_pdf(
                    book_id, book_type, brand, title,
                    author, subtitle, content_text, cover_path
                )
                book["pdf_path"] = pdf_path
            except Exception as e:
                print(f"[Publisher] ❌ PDF failed for {book_id}: {e}")

            # Generate EPUB (only for text-heavy types)
            if book_type in EPUB_TYPES:
                try:
                    epub_path = create_epub(
                        book_id, book_type, brand, title,
                        author, subtitle, content_text, cover_path
                    )
                    book["epub_path"] = epub_path
                except Exception as e:
                    print(f"[Publisher] ❌ EPUB failed for {book_id}: {e}")

            # Update book status
            book["status"] = "published"
            book["publish_date"] = TODAY
            book["formats"] = []
            if pdf_path:
                book["formats"].append("PDF")
            if epub_path:
                book["formats"].append("EPUB")

            # Append to master publish log
            publish_record = {
                "book_id": book_id,
                "title": title,
                "author": author,
                "brand": brand,
                "book_type": book_type,
                "niche": book.get("niche", ""),
                "keywords": meta.get("keywords", []),
                "price_ebook": meta.get("price_ebook", 2.99),
                "price_print": meta.get("price_print", 8.99),
                "pdf_path": pdf_path,
                "epub_path": epub_path,
                "cover_path": cover_path,
                "publish_date": TODAY,
                "status": "ready_to_upload",
                "platforms": list(CONFIG["platforms"].keys()),
                "kdp_category": meta.get("kdp_category_1", ""),
                "description": meta.get("description", "")
            }
            published.append(publish_record)
            print(f"[Publisher] ✅ {title} — {book['formats']}")

        except Exception as e:
            print(f"[Publisher] ❌ Error publishing {book.get('title', 'unknown')}: {e}")

    # Save updated log
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)

    # Save master publish log
    master_log = []
    master_path = "books/master_publish_log.json"
    if os.path.exists(master_path):
        with open(master_path) as f:
            master_log = json.load(f)

    master_log.extend(published)

    with open(master_path, "w") as f:
        json.dump(master_log, f, indent=2)

    # Update brain
    BRAIN["monthly_stats"]["books_published"] += len(published)
    BRAIN["monthly_stats"]["total_books_live"] += len(published)
    BRAIN["agent_skill_levels"]["publisher_agent"] = min(10, BRAIN["agent_skill_levels"]["publisher_agent"] + 0.05)
    BRAIN["last_updated"] = TODAY
    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["publisher_agent"]["xp"] += len(published) * 5
    skills["agents"]["publisher_agent"]["improvements"].append(f"{TODAY}: Published {len(published)} books")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"\n[Publisher] ✅ Total books ready: {len(published)}")
    print(f"[Publisher] ✅ Total books in empire: {BRAIN['monthly_stats']['total_books_live']}")
    return published

if __name__ == "__main__":
    run_publisher_agent()
