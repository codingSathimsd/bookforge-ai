"""
CEO Agent - VisionX BookForge AI
Runs every Monday. Sets weekly strategy, niche priorities, brand quotas.
Reads brain.json → updates strategy.json
"""

import json
import os
import datetime
import google.generativeai as genai

# ── Load config ──────────────────────────────────────────────────────────────
with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/niches.json") as f:
    NICHES = json.load(f)

with open("brain/competitor_data.json") as f:
    COMPETITOR = json.load(f)

with open("brain/strategy.json") as f:
    STRATEGY = json.load(f)

# ── AI Setup ─────────────────────────────────────────────────────────────────
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

def build_ceo_prompt():
    top_niches = NICHES["niches"][:5]
    weaknesses = COMPETITOR.get("their_weaknesses", [])
    brain_notes = BRAIN.get("strategy_notes", [])
    return f"""
You are the CEO of VisionX Books, an automated Amazon KDP publishing empire.
Today is {TODAY}. Your job is to set this week's strategy.

MASTER BRANDS:
- StoryNest Kids (kids story books)
- ColorBurst Books (coloring books)
- ScholarEdge (student notebooks, class books)
- MindSpace Journals (journals, planners, activity books)
- WiseLeaf Press (non-fiction: parenting, finance, education)

CURRENT TOP NICHES: {json.dumps(top_niches, indent=2)}
COMPETITOR WEAKNESSES: {json.dumps(weaknesses, indent=2)}
PREVIOUS BRAIN NOTES: {json.dumps(brain_notes, indent=2)}
TOTAL BOOKS PUBLISHED SO FAR: {BRAIN['monthly_stats']['total_books_live']}

YOUR TASK: Respond ONLY in valid JSON with this exact structure:
{{
  "week_focus": "one sentence strategy for this week",
  "priority_niches": ["niche1", "niche2", "niche3"],
  "avoid_niches": ["niche to avoid"],
  "brand_quotas": {{
    "StoryNest Kids": 8,
    "ColorBurst Books": 6,
    "ScholarEdge": 7,
    "MindSpace Journals": 7,
    "WiseLeaf Press": 7
  }},
  "pricing_adjustments": {{}},
  "ceo_notes": ["note1", "note2"],
  "blue_ocean_opportunities": ["opportunity1", "opportunity2"]
}}
Respond with ONLY valid JSON. No explanation. No markdown.
"""

def run_ceo_agent():
    print(f"[CEO] Running CEO strategy session — {TODAY}")

    prompt = build_ceo_prompt()
    response = model.generate_content(prompt)
    raw = response.text.strip()

    # Clean JSON
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    result = json.loads(raw)

    # Update strategy.json
    STRATEGY["week"] = STRATEGY.get("week", 0) + 1
    STRATEGY["last_updated"] = TODAY
    STRATEGY["current_focus"] = result["week_focus"]
    STRATEGY["priority_niches"] = result["priority_niches"]
    STRATEGY["avoid_niches"] = result["avoid_niches"]
    STRATEGY["brand_quotas"] = result["brand_quotas"]
    STRATEGY["ceo_notes"] = result["ceo_notes"]

    with open("brain/strategy.json", "w") as f:
        json.dump(STRATEGY, f, indent=2)

    # Update brain.json
    BRAIN["strategy_notes"] = result["ceo_notes"]
    BRAIN["blue_ocean_niches"] = result.get("blue_ocean_opportunities", [])
    BRAIN["last_updated"] = TODAY
    BRAIN["agent_skill_levels"]["ceo_agent"] = min(10, BRAIN["agent_skill_levels"]["ceo_agent"] + 0.1)

    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update skills.json
    with open("brain/skills.json") as f:
        skills = json.load(f)
    skills["agents"]["ceo_agent"]["xp"] += 10
    skills["agents"]["ceo_agent"]["improvements"].append(f"{TODAY}: Set week {STRATEGY['week']} strategy")
    skills["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print(f"[CEO] ✅ Strategy set: {result['week_focus']}")
    print(f"[CEO] ✅ Priority niches: {result['priority_niches']}")
    print(f"[CEO] ✅ strategy.json + brain.json updated")

if __name__ == "__main__":
    run_ceo_agent()
