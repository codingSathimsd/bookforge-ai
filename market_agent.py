"""
Market Research Agent - VisionX BookForge AI
Runs daily at 6 AM. Scrapes Amazon bestseller lists, finds hot niches,
updates niches.json and brain.json.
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

with open("brain/strategy.json") as f:
    STRATEGY = json.load(f)

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

AMAZON_BSR_URLS = [
    ("Kids Books", "https://www.amazon.com/Best-Sellers-Books-Children/zgbs/books/4/"),
    ("Coloring Books", "https://www.amazon.com/Best-Sellers-Books-Coloring/zgbs/books/13128539011/"),
    ("Self Help", "https://www.amazon.com/Best-Sellers-Books-Self-Help/zgbs/books/44/"),
    ("Education", "https://www.amazon.com/Best-Sellers-Books-Education/zgbs/books/75/"),
    ("Parenting", "https://www.amazon.com/Best-Sellers-Books-Parenting/zgbs/books/4736/"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

def scrape_amazon_bsr(category_name, url):
    """Scrape Amazon BSR page for top book titles."""
    try:
        time.sleep(3)
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print(f"[Market] ⚠️ Could not fetch {category_name} — status {resp.status_code}")
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        titles = []

        # Amazon BSR title selectors
        for tag in soup.select("._cDEzb_p13n-sc-css-line-clamp-1_1Fn1y, .p13n-sc-truncate-desktop-type2, .a-size-small.a-link-normal"):
            text = tag.get_text(strip=True)
            if text and len(text) > 5:
                titles.append(text)
            if len(titles) >= 20:
                break

        print(f"[Market] ✅ {category_name}: found {len(titles)} titles")
        return titles

    except Exception as e:
        print(f"[Market] ⚠️ Error scraping {category_name}: {e}")
        return []

def analyze_with_ai(all_scraped):
    """Use Gemini to analyze scraped data and extract hot niches."""
    prompt = f"""
You are a KDP market research expert.
Analyze these Amazon bestselling book titles scraped today ({TODAY}):

{json.dumps(all_scraped, indent=2)}

Current brain knowledge: {json.dumps(BRAIN.get('top_niches', []), indent=2)}
Current strategy focus: {STRATEGY.get('current_focus', 'Launch all brands')}

Respond ONLY in valid JSON with this exact structure:
{{
  "hot_niches": [
    {{"name": "niche name", "brand": "matching sub-brand", "score": 85, "competition": "medium", "keywords": ["kw1","kw2","kw3"]}}
  ],
  "blue_ocean_niches": ["underserved niche 1", "underserved niche 2"],
  "trending_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "market_insights": ["insight1", "insight2"]
}}
Sub-brands: StoryNest Kids, ColorBurst Books, ScholarEdge, MindSpace Journals, WiseLeaf Press
Respond with ONLY valid JSON. No explanation. No markdown.
"""
    response = model.generate_content(prompt)
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())

def run_market_agent():
    print(f"[Market] Running market research — {TODAY}")

    all_scraped = {}
    for category_name, url in AMAZON_BSR_URLS:
        titles = scrape_amazon_bsr(category_name, url)
        if titles:
            all_scraped[category_name] = titles

    if not all_scraped:
        print("[Market] ⚠️ No data scraped. Using AI fallback for niche ideas.")
        all_scraped = {"fallback": ["Using AI knowledge for niche research"]}

    result = analyze_with_ai(all_scraped)

    # Update niches.json — merge new hot niches
    existing_names = {n["name"] for n in NICHES["niches"]}
    for niche in result.get("hot_niches", []):
        if niche["name"] not in existing_names:
            NICHES["niches"].append({
                "name": niche["name"],
                "brand": niche.get("brand", "StoryNest Kids"),
                "score": niche.get("score", 50),
                "competition": niche.get("competition", "unknown"),
                "keywords": niche.get("keywords", []),
                "status": "pending"
            })
        else:
            # Update existing score
            for existing in NICHES["niches"]:
                if existing["name"] == niche["name"]:
                    existing["score"] = niche.get("score", existing["score"])
                    existing["keywords"] = niche.get("keywords", existing["keywords"])

    # Sort by score
    NICHES["niches"].sort(key=lambda x: x.get("score", 0), reverse=True)
    NICHES["last_updated"] = TODAY

    with open("brain/niches.json", "w") as f:
        json.dump(NICHES, f, indent=2)

    # Update brain.json
    BRAIN["top_niches"] = [n["name"] for n in NICHES["niches"][:10]]
    BRAIN["blue_ocean_niches"] = result.get("blue_ocean_niches", [])
    BRAIN["keyword_bank"] = list(set(BRAIN.get("keyword_bank", []) + result.get("trending_keywords", [])))[:100]
    BRAIN["last_updated"] = TODAY
    BRAIN["agent_skill_levels"]["market_agent"] = min(10, BRAIN["agent_skill_levels"]["market_agent"] + 0.05)

    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills.json
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["market_agent"]["xp"] += 5
    skills["agents"]["market_agent"]["improvements"].append(f"{TODAY}: Researched {len(all_scraped)} categories")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"[Market] ✅ Found {len(result.get('hot_niches',[]))} hot niches")
    print(f"[Market] ✅ Blue ocean gaps: {result.get('blue_ocean_niches', [])}")
    print(f"[Market] ✅ niches.json + brain.json updated")

if __name__ == "__main__":
    run_market_agent()
