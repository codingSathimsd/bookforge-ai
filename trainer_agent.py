"""
Trainer Agent - VisionX BookForge AI
Runs nightly at 11 PM. 360° learning system:
1. Reads daily news via RSS feeds
2. Tracks Amazon BSR changes
3. Analyzes competitor moves
Updates brain.json with all learnings. Makes every agent smarter tomorrow.
"""

import json
import os
import datetime
import feedparser
import google.generativeai as genai

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/skills.json") as f:
    SKILLS = json.load(f)

with open("brain/competitor_data.json") as f:
    COMPETITOR = json.load(f)

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

# RSS Feeds for learning
RSS_FEEDS = [
    ("Publishing Industry", "https://publishingperspectives.com/feed/"),
    ("KDP Self Publishing", "https://selfpublishingadvice.org/feed/"),
    ("Amazon News", "https://feeds.feedburner.com/AmazonWebServicesBlog"),
    ("Children Books", "https://www.publishersweekly.com/pw/feeds/childrens.xml"),
    ("Book Marketing", "https://www.bookbaby.com/blog/feed/"),
    ("Education News", "https://www.edweek.org/rss/articles.xml"),
    ("Parenting", "https://rss.nytimes.com/services/xml/rss/nyt/Parenting.xml"),
    ("Finance India", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"),
]

def fetch_rss_news():
    """Fetch news from all RSS feeds."""
    all_articles = []
    for feed_name, url in RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            articles = []
            for entry in feed.entries[:5]:
                articles.append({
                    "title": entry.get("title", ""),
                    "summary": entry.get("summary", "")[:300],
                    "link": entry.get("link", ""),
                })
            all_articles.append({"source": feed_name, "articles": articles})
            print(f"[Trainer] 📰 {feed_name}: {len(articles)} articles")
        except Exception as e:
            print(f"[Trainer] ⚠️ RSS error for {feed_name}: {e}")

    return all_articles

def analyze_and_learn(news_data, competitor_data):
    """Use Gemini to extract actionable learnings from today's data."""
    news_summary = []
    for source in news_data:
        for article in source.get("articles", [])[:3]:
            if article["title"]:
                news_summary.append(f"[{source['source']}] {article['title']}: {article['summary'][:150]}")

    current_brain_notes = BRAIN.get("strategy_notes", [])
    current_skills = BRAIN.get("agent_skill_levels", {})

    prompt = f"""
You are the learning system for a KDP publishing automation empire called BookForge AI.
Today is {TODAY}. Analyze today's news and data to extract publishing insights.

TODAY'S NEWS:
{chr(10).join(news_summary[:20])}

COMPETITOR WEAKNESSES KNOWN: {json.dumps(COMPETITOR.get('their_weaknesses', [])[:5])}
CURRENT BRAIN STRATEGY: {json.dumps(current_brain_notes[:3])}

YOUR TASK: Extract only what's useful for our KDP publishing business.
Focus on: trending topics, new niches, writing tips, cover design trends, pricing insights.

Respond ONLY in valid JSON:
{{
  "new_niche_ideas": ["niche idea 1", "niche idea 2", "niche idea 3"],
  "writing_improvements": ["tip to improve book quality 1", "tip 2"],
  "cover_design_tips": ["cover tip 1", "cover tip 2"],
  "pricing_insights": ["pricing insight 1"],
  "trending_topics": ["topic 1", "topic 2", "topic 3"],
  "keyword_additions": ["new keyword 1", "new keyword 2", "new keyword 3"],
  "agent_upgrades": {{
    "content_agent": "specific improvement for tomorrow",
    "seo_agent": "specific improvement for tomorrow",
    "cover_agent": "specific improvement for tomorrow",
    "market_agent": "specific improvement for tomorrow"
  }},
  "daily_summary": "One paragraph summary of what was learned today"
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

def upgrade_agent_prompts(learnings):
    """Save agent-specific improvements for tomorrow."""
    upgrades = learnings.get("agent_upgrades", {})
    upgrades_path = "brain/agent_upgrades.json"

    existing = {}
    if os.path.exists(upgrades_path):
        with open(upgrades_path) as f:
            existing = json.load(f)

    existing[TODAY] = upgrades
    # Keep last 30 days
    if len(existing) > 30:
        oldest = sorted(existing.keys())[0]
        del existing[oldest]

    with open(upgrades_path, "w") as f:
        json.dump(existing, f, indent=2)

def run_trainer_agent():
    print(f"[Trainer] Running 360° learning system — {TODAY}")

    # Step 1: Fetch news
    print("[Trainer] 📰 Fetching RSS news feeds...")
    news_data = fetch_rss_news()

    # Step 2: Analyze + learn
    print("[Trainer] 🧠 Analyzing with Gemini...")
    learnings = analyze_and_learn(news_data, COMPETITOR)

    # Step 3: Update brain.json with all learnings
    # New niche ideas → niches.json
    with open("brain/niches.json") as f:
        niches = json.load(f)

    existing_names = {n["name"] for n in niches["niches"]}
    brands_cycle = ["StoryNest Kids", "ColorBurst Books", "ScholarEdge", "MindSpace Journals", "WiseLeaf Press"]
    for i, niche_idea in enumerate(learnings.get("new_niche_ideas", [])):
        if niche_idea not in existing_names:
            niches["niches"].append({
                "name": niche_idea,
                "brand": brands_cycle[i % len(brands_cycle)],
                "score": 60,
                "competition": "unknown",
                "keywords": learnings.get("keyword_additions", [])[:3],
                "status": "pending"
            })

    niches["last_updated"] = TODAY
    with open("brain/niches.json", "w") as f:
        json.dump(niches, f, indent=2)

    # Update brain.json
    BRAIN["writing_improvements"] = (
        BRAIN.get("writing_improvements", []) + learnings.get("writing_improvements", [])
    )[-30:]

    BRAIN["cover_styles_that_sell"] = (
        BRAIN.get("cover_styles_that_sell", []) + learnings.get("cover_design_tips", [])
    )[-20:]

    BRAIN["keyword_bank"] = list(set(
        BRAIN.get("keyword_bank", []) + learnings.get("keyword_additions", [])
    ))[:100]

    BRAIN["daily_news_digest"].append({
        "date": TODAY,
        "summary": learnings.get("daily_summary", ""),
        "trending": learnings.get("trending_topics", []),
    })
    BRAIN["daily_news_digest"] = BRAIN["daily_news_digest"][-30:]

    # Increment all agent skill levels slightly (daily learning)
    for agent in BRAIN["agent_skill_levels"]:
        BRAIN["agent_skill_levels"][agent] = min(10, BRAIN["agent_skill_levels"][agent] + 0.02)

    BRAIN["learned_today"] = {
        "date": TODAY,
        "niches_added": len(learnings.get("new_niche_ideas", [])),
        "keywords_added": len(learnings.get("keyword_additions", [])),
        "summary": learnings.get("daily_summary", ""),
    }
    BRAIN["last_updated"] = TODAY

    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Save agent-specific upgrades
    upgrade_agent_prompts(learnings)

    # Update skills
    SKILLS["agents"]["trainer_agent"]["xp"] += 10
    SKILLS["agents"]["trainer_agent"]["improvements"].append(
        f"{TODAY}: Learned {len(learnings.get('new_niche_ideas', []))} new niches, "
        f"{len(learnings.get('keyword_additions', []))} keywords"
    )
    SKILLS["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(SKILLS, f, indent=2)

    print(f"[Trainer] ✅ New niches learned: {learnings.get('new_niche_ideas', [])}")
    print(f"[Trainer] ✅ Daily summary: {learnings.get('daily_summary', '')[:150]}")
    print(f"[Trainer] ✅ brain.json + niches.json updated for tomorrow")

if __name__ == "__main__":
    run_trainer_agent()
