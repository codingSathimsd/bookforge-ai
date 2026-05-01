"""
Content Agent - VisionX BookForge AI
Runs daily at 8 AM. Generates full book content for each category.
Uses Gemini (primary) + Groq (fallback). Reads brain.json to improve daily.
"""

import json
import os
import datetime
import uuid
import google.generativeai as genai
from groq import Groq

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/niches.json") as f:
    NICHES = json.load(f)

with open("brain/strategy.json") as f:
    STRATEGY = json.load(f)

with open("brain/competitor_data.json") as f:
    COMPETITOR = json.load(f)

# AI Setup
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
gemini = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])
groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

def call_ai(prompt, use_groq=False):
    """Call Gemini first, fallback to Groq."""
    if use_groq:
        response = groq_client.chat.completions.create(
            model=CONFIG["ai"]["groq_model"],
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4000,
        )
        return response.choices[0].message.content
    else:
        try:
            response = gemini.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"[Content] Gemini failed: {e}, switching to Groq")
            response = groq_client.chat.completions.create(
                model=CONFIG["ai"]["groq_model"],
                messages=[{"role": "user", "content": prompt}],
                max_tokens=4000,
            )
            return response.choices[0].message.content

# ── BOOK CONTENT GENERATORS ───────────────────────────────────────────────────

def generate_kids_story(niche, metadata):
    brain_insights = BRAIN.get("writing_improvements", [])
    competitor_weaknesses = COMPETITOR.get("competitor_weaknesses", [])
    prompt = f"""
Write a complete children's picture book story.
Niche: {niche}
Title: {metadata['title']}
Target Audience: {metadata.get('target_audience', 'Children aged 3-8')}
Brain Insights: {json.dumps(brain_insights[:3])}
Avoid these competitor weaknesses: {json.dumps(competitor_weaknesses[:2])}

REQUIREMENTS:
- 800-1000 words total
- 32 pages worth of content
- Simple, engaging language for children aged 3-8
- Each page: 1-3 sentences + [ILLUSTRATION: description of what to draw]
- Moral lesson at the end
- Start each page with "PAGE [number]:"
- Make it fun, colorful, educational

Write the full story now:
"""
    return call_ai(prompt)

def generate_coloring_book(niche, metadata):
    prompt = f"""
Create a coloring book page list and intro text.
Niche: {niche}
Title: {metadata['title']}

REQUIREMENTS:
- Introduction page (200 words for parents/kids)
- List 50 coloring page themes with descriptions
- Each theme: "[PAGE NUMBER]. [THEME]: [detailed description of what to draw as line art]"
- Themes should be: animals, nature, fantasy, educational, fun
- End with a "About This Book" section (100 words)

Write the complete coloring book content plan:
"""
    return call_ai(prompt)

def generate_notebook(niche, metadata):
    prompt = f"""
Create the front matter and interior content plan for a student notebook.
Niche: {niche}
Title: {metadata['title']}

REQUIREMENTS:
- Cover page text
- Copyright page (use pen name: {metadata['author']})
- Introduction for students (200 words)
- How to use this notebook (100 words)
- 120 ruled pages description
- Study tips section (300 words)
- Goal setting pages (3 pages described)
- Monthly calendar template description
- "About the Publisher" page

Write all content sections:
"""
    return call_ai(prompt)

def generate_nonfiction(niche, metadata):
    brain_insights = BRAIN.get("writing_improvements", [])
    prompt = f"""
Write a complete non-fiction book.
Niche: {niche}
Title: {metadata['title']}
Author: {metadata['author']}
Target Audience: {metadata.get('target_audience', 'Adults')}
Brain Insights: {json.dumps(brain_insights[:3])}

REQUIREMENTS:
- 15,000-20,000 words
- 8-10 chapters
- Introduction + Conclusion
- Each chapter: 1500-2000 words
- Practical tips, actionable advice
- Indian context where relevant
- Professional, authoritative tone
- Include: chapter summaries, key takeaways

Write the FULL book content now (all chapters):
"""
    return call_ai(prompt)

def generate_journal(niche, metadata):
    prompt = f"""
Create the complete interior content for a journal/planner.
Niche: {niche}
Title: {metadata['title']}

REQUIREMENTS:
- Motivational introduction (300 words)
- How to use this journal (200 words)
- Daily journal prompt pages (describe 30 unique prompts)
- Weekly reflection template
- Monthly goals page template
- Gratitude section (describe layout)
- Habit tracker template
- Inspirational quotes (20 unique quotes)
- "Notes" section description
- Back matter: About This Journal (100 words)

Write all content:
"""
    return call_ai(prompt)

def generate_activity_book(niche, metadata):
    prompt = f"""
Create a complete activity book for children.
Niche: {niche}
Title: {metadata['title']}
Target: {metadata.get('target_audience', 'Children aged 4-10')}

REQUIREMENTS:
- Welcome page (100 words)
- 40 activity pages described:
  * Word searches (5)
  * Mazes (5)
  * Connect the dots (5)
  * Fill in the blanks (5)
  * Coloring pages (5)
  * Matching games (5)
  * Drawing prompts (5)
  * Fun facts pages (5)
- Each activity: title + full description + instructions
- End with certificate of completion

Write all content:
"""
    return call_ai(prompt)

def generate_class_book(niche, metadata):
    prompt = f"""
Write a complete educational class book/study guide.
Niche: {niche}
Title: {metadata['title']}
Target: {metadata.get('target_audience', 'Students')}

REQUIREMENTS:
- 15,000 words
- 10 chapters/units
- Each unit: learning objectives, content (1200 words), exercises, quiz (10 questions with answers)
- Introduction for teachers/parents
- How to use this book
- Answer key at the end
- Simple clear educational language
- Indian curriculum friendly

Write the complete book:
"""
    return call_ai(prompt)

# ── MAIN ORCHESTRATOR ─────────────────────────────────────────────────────────

BOOK_TYPE_MAP = {
    "kids_story": ("StoryNest Kids", generate_kids_story),
    "coloring_book": ("ColorBurst Books", generate_coloring_book),
    "notebook": ("ScholarEdge", generate_notebook),
    "nonfiction": ("WiseLeaf Press", generate_nonfiction),
    "journal": ("MindSpace Journals", generate_journal),
    "activity_book": ("MindSpace Journals", generate_activity_book),
    "class_book": ("ScholarEdge", generate_class_book),
}

DAILY_PLAN = [
    ("kids_story", "StoryNest Kids"),
    ("coloring_book", "ColorBurst Books"),
    ("notebook", "ScholarEdge"),
    ("journal", "MindSpace Journals"),
    ("nonfiction", "WiseLeaf Press"),
    ("activity_book", "MindSpace Journals"),
    ("class_book", "ScholarEdge"),
]

def get_best_niche_for_brand(brand):
    """Pick the highest scored pending niche for this brand."""
    pending = [n for n in NICHES["niches"] if n.get("brand") == brand and n.get("status") == "pending"]
    if not pending:
        # Fallback — pick any pending
        pending = [n for n in NICHES["niches"] if n.get("status") == "pending"]
    if not pending:
        return NICHES["niches"][0]["name"] if NICHES["niches"] else "General Interest Book"
    return pending[0]["name"]

def mark_niche_used(niche_name):
    for n in NICHES["niches"]:
        if n["name"] == niche_name:
            n["status"] = "in_progress"
    with open("brain/niches.json", "w") as f:
        json.dump(NICHES, f, indent=2)

def run_content_agent():
    print(f"[Content] Running content generation — {TODAY}")

    from agents.seo_agent import run_seo_agent

    books_generated = []

    for book_type, brand in DAILY_PLAN:
        try:
            niche = get_best_niche_for_brand(brand)
            book_id = f"{brand.lower().replace(' ', '_')}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

            print(f"[Content] 📝 Generating {book_type} — {niche}")

            # Step 1: SEO metadata
            metadata = run_seo_agent(book_id, book_type, brand, niche)

            # Step 2: Generate content
            _, generator_fn = BOOK_TYPE_MAP[book_type]
            content = generator_fn(niche, metadata)

            # Step 3: Save draft
            draft_path = f"books/drafts/{book_id}_content.txt"
            with open(draft_path, "w", encoding="utf-8") as f:
                f.write(f"TITLE: {metadata['title']}\n")
                f.write(f"AUTHOR: {metadata['author']}\n")
                f.write(f"BRAND: {brand}\n")
                f.write(f"NICHE: {niche}\n")
                f.write(f"BOOK_TYPE: {book_type}\n")
                f.write(f"DATE: {TODAY}\n")
                f.write(f"BOOK_ID: {book_id}\n")
                f.write("=" * 60 + "\n\n")
                f.write(content)

            mark_niche_used(niche)

            books_generated.append({
                "book_id": book_id,
                "book_type": book_type,
                "brand": brand,
                "niche": niche,
                "title": metadata["title"],
                "status": "draft_ready"
            })

            print(f"[Content] ✅ {metadata['title']} — saved to {draft_path}")

        except Exception as e:
            print(f"[Content] ❌ Error generating {book_type}: {e}")

    # Save today's generation log
    log_path = f"books/drafts/generation_log_{TODAY}.json"
    with open(log_path, "w") as f:
        json.dump({"date": TODAY, "books": books_generated}, f, indent=2)

    # Update brain
    BRAIN["agent_skill_levels"]["content_agent"] = min(10, BRAIN["agent_skill_levels"]["content_agent"] + 0.05)
    BRAIN["writing_improvements"].append(f"{TODAY}: Generated {len(books_generated)} books")
    BRAIN["writing_improvements"] = BRAIN["writing_improvements"][-30:]
    BRAIN["last_updated"] = TODAY
    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["content_agent"]["xp"] += len(books_generated) * 5
    skills["agents"]["content_agent"]["improvements"].append(f"{TODAY}: Generated {len(books_generated)} books")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"\n[Content] ✅ Total books generated today: {len(books_generated)}")
    return books_generated

if __name__ == "__main__":
    run_content_agent()
