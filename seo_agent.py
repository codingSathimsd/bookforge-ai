"""
SEO Agent - VisionX BookForge AI
Called per book. Generates KDP-optimized title, subtitle,
description, 7 keywords. Writes metadata JSON file.
"""

import json
import os
import sys
import datetime
import google.generativeai as genai

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/niches.json") as f:
    NICHES = json.load(f)

with open("brain/competitor_data.json") as f:
    COMPETITOR = json.load(f)

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

def generate_seo_metadata(book_type, brand, niche, pen_name):
    brand_config = CONFIG["brands"][brand]
    competitor_keywords = COMPETITOR.get("their_top_keywords", [])
    brain_keywords = BRAIN.get("keyword_bank", [])
    weaknesses = COMPETITOR.get("competitor_weaknesses", [])
    price_ebook = brand_config["price_ebook"]
    price_print = brand_config["price_print"]
    kdp_category = brand_config["kdp_category"]

    prompt = f"""
You are a KDP SEO expert. Generate optimized metadata for a book.

Book Type: {book_type}
Brand: {brand}
Niche: {niche}
Pen Name: {pen_name}
KDP Category: {kdp_category}
eBook Price: ${price_ebook}
Print Price: ${price_print}
Competitor Keywords to Beat: {json.dumps(competitor_keywords[:10])}
Our Keyword Bank: {json.dumps(brain_keywords[:20])}
Competitor Weaknesses to Exploit: {json.dumps(weaknesses[:3])}
Today: {TODAY}

KDP SEO RULES:
- Title max 200 chars, must include main keyword
- Subtitle max 200 chars, includes secondary keywords
- Description: 4000 chars max, uses HTML <br>, <b> tags
- Keywords: exactly 7, each under 50 chars, no brand names, no competitor names
- Use emotional trigger words: "perfect", "essential", "complete", "ultimate"
- Price books to compete: ebook ${price_ebook}, print ${price_print}

Respond ONLY in valid JSON:
{{
  "title": "Complete book title with main keyword",
  "subtitle": "Subtitle with secondary keywords — A Gift for [audience]",
  "author": "{pen_name}",
  "description": "Full HTML description under 4000 chars. Use <br><br> for paragraphs, <b> for emphasis. Start with a hook. List benefits. End with call to action.",
  "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5", "keyword6", "keyword7"],
  "kdp_category_1": "{kdp_category}",
  "kdp_category_2": "Secondary category",
  "price_ebook": {price_ebook},
  "price_print": {price_print},
  "target_audience": "Description of target reader",
  "seo_score": 85
}}
Respond ONLY with valid JSON. No markdown. No explanation.
"""

    response = model.generate_content(prompt)
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())

def run_seo_agent(book_id, book_type, brand, niche):
    print(f"[SEO] Generating metadata for: {niche} ({brand})")

    brand_config = CONFIG["brands"][brand]
    pen_name = brand_config["pen_name"]

    metadata = generate_seo_metadata(book_type, brand, niche, pen_name)

    # Save metadata file
    os.makedirs("books/drafts", exist_ok=True)
    metadata_path = f"books/drafts/{book_id}_metadata.json"
    metadata["book_id"] = book_id
    metadata["book_type"] = book_type
    metadata["brand"] = brand
    metadata["niche"] = niche
    metadata["generated_date"] = TODAY
    metadata["status"] = "metadata_ready"

    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    # Update brain
    BRAIN["best_performing_titles"].append(metadata["title"])
    BRAIN["best_performing_titles"] = BRAIN["best_performing_titles"][-50:]
    BRAIN["keyword_bank"] = list(set(BRAIN.get("keyword_bank", []) + metadata["keywords"]))[:100]
    BRAIN["agent_skill_levels"]["seo_agent"] = min(10, BRAIN["agent_skill_levels"]["seo_agent"] + 0.05)
    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["seo_agent"]["xp"] += 3
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"[SEO] ✅ Title: {metadata['title']}")
    print(f"[SEO] ✅ Keywords: {metadata['keywords']}")
    print(f"[SEO] ✅ Saved: {metadata_path}")

    return metadata

if __name__ == "__main__":
    # Called with: python seo_agent.py <book_id> <book_type> <brand> <niche>
    if len(sys.argv) >= 5:
        run_seo_agent(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        # Test run
        run_seo_agent("test_001", "kids_story", "StoryNest Kids", "Bedtime Stories for Toddlers")
