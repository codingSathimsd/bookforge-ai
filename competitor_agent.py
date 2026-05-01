"""
Competitor Agent - VisionX BookForge AI
Runs daily at 7 AM. Reverse-engineers top competitors.
Finds weaknesses, gaps, and our counter-moves.
Updates competitor_data.json and brain.json.
"""

import json
import os
import datetime
import time
import requests
from bs4 import BeautifulSoup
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

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

COMPETITOR_SEARCH_URLS = [
    "https://www.amazon.com/s?k=kids+bedtime+stories&i=stripbooks",
    "https://www.amazon.com/s?k=coloring+books+adults&i=stripbooks",
    "https://www.amazon.com/s?k=student+notebooks&i=stripbooks",
    "https://www.amazon.com/s?k=gratitude+journal&i=stripbooks",
    "https://www.amazon.com/s?k=parenting+toddlers+book&i=stripbooks",
]

def scrape_competitor_listings(url):
    """Scrape Amazon search results for competitor data."""
    try:
        time.sleep(4)
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        books = []

        for item in soup.select("[data-component-type='s-search-result']")[:10]:
            title_el = item.select_one("h2 .a-text-normal, h2 a span")
            price_el = item.select_one(".a-price .a-offscreen")
            rating_el = item.select_one(".a-icon-alt")
            reviews_el = item.select_one(".a-size-small .a-link-normal")

            title = title_el.get_text(strip=True) if title_el else "Unknown"
            price = price_el.get_text(strip=True) if price_el else "N/A"
            rating = rating_el.get_text(strip=True) if rating_el else "N/A"
            reviews = reviews_el.get_text(strip=True) if reviews_el else "0"

            if title != "Unknown":
                books.append({
                    "title": title,
                    "price": price,
                    "rating": rating,
                    "reviews": reviews
                })

        return books
    except Exception as e:
        print(f"[Competitor] ⚠️ Scrape error: {e}")
        return []

def analyze_competitors(all_data):
    """Use Gemini to extract weaknesses and counter-strategies."""
    top_niches = [n["name"] for n in NICHES["niches"][:5]]
    prompt = f"""
You are a competitive intelligence expert for an Amazon KDP publishing business.
Today is {TODAY}. Analyze these competitor book listings:

{json.dumps(all_data, indent=2)}

Our target niches: {json.dumps(top_niches)}
Our brands: StoryNest Kids, ColorBurst Books, ScholarEdge, MindSpace Journals, WiseLeaf Press

TASK: Find their weaknesses so we can dominate them.
Respond ONLY in valid JSON:
{{
  "competitor_weaknesses": ["weakness1", "weakness2", "weakness3"],
  "their_top_keywords": ["kw1", "kw2", "kw3", "kw4", "kw5"],
  "pricing_patterns": {{"avg_ebook": "3.99", "avg_print": "8.99"}},
  "title_patterns": ["pattern1", "pattern2"],
  "blue_ocean_gaps": ["gap we can exploit 1", "gap2"],
  "our_counter_moves": ["counter strategy 1", "counter strategy 2"],
  "domination_tactics": ["tactic1", "tactic2"]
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

def run_competitor_agent():
    print(f"[Competitor] Running competitor analysis — {TODAY}")

    all_data = {}
    for url in COMPETITOR_SEARCH_URLS:
        keyword = url.split("k=")[1].split("&")[0].replace("+", " ")
        books = scrape_competitor_listings(url)
        if books:
            all_data[keyword] = books
            print(f"[Competitor] ✅ {keyword}: found {len(books)} competitors")

    if not all_data:
        print("[Competitor] ⚠️ Using AI-only analysis")
        all_data = {"fallback": [{"title": "AI-based competitor analysis", "price": "$3.99", "rating": "4.5 out of 5 stars", "reviews": "500"}]}

    result = analyze_competitors(all_data)

    # Update competitor_data.json
    COMPETITOR["last_updated"] = TODAY
    COMPETITOR["their_weaknesses"] = result.get("competitor_weaknesses", [])
    COMPETITOR["their_top_keywords"] = result.get("their_top_keywords", [])
    COMPETITOR["their_pricing"] = result.get("pricing_patterns", {})
    COMPETITOR["blue_ocean_gaps"] = result.get("blue_ocean_gaps", [])
    COMPETITOR["our_counter_moves"] = result.get("our_counter_moves", [])

    # Keep history of competitors
    for category, books in all_data.items():
        for book in books[:3]:
            book["category"] = category
            book["scraped_date"] = TODAY
            COMPETITOR["competitors"].append(book)

    # Keep only last 100 competitors
    COMPETITOR["competitors"] = COMPETITOR["competitors"][-100:]

    with open("brain/competitor_data.json", "w") as f:
        json.dump(COMPETITOR, f, indent=2)

    # Update brain.json
    BRAIN["competitor_weaknesses"] = result.get("competitor_weaknesses", [])
    BRAIN["blue_ocean_niches"] = list(set(BRAIN.get("blue_ocean_niches", []) + result.get("blue_ocean_gaps", [])))[:20]
    BRAIN["keyword_bank"] = list(set(BRAIN.get("keyword_bank", []) + result.get("their_top_keywords", [])))[:100]
    BRAIN["last_updated"] = TODAY
    BRAIN["agent_skill_levels"]["competitor_agent"] = min(10, BRAIN["agent_skill_levels"]["competitor_agent"] + 0.05)

    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["competitor_agent"]["xp"] += 5
    skills["agents"]["competitor_agent"]["improvements"].append(f"{TODAY}: Analyzed {len(all_data)} competitor categories")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"[Competitor] ✅ Weaknesses found: {result.get('competitor_weaknesses', [])}")
    print(f"[Competitor] ✅ Blue ocean gaps: {result.get('blue_ocean_gaps', [])}")
    print(f"[Competitor] ✅ competitor_data.json + brain.json updated")

if __name__ == "__main__":
    run_competitor_agent()
