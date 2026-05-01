"""
HR Agent - VisionX BookForge AI
Runs every Sunday. Reviews all agent performance.
Grades each agent, identifies weak points, upgrades prompts.
Ensures the whole team improves week over week.
"""

import json
import os
import datetime
import google.generativeai as genai

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/skills.json") as f:
    SKILLS = json.load(f)

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(CONFIG["ai"]["gemini_model"])

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

def evaluate_agents():
    """Use Gemini to evaluate all agents and give upgrade recommendations."""
    agent_data = []
    for agent_name, agent_info in SKILLS["agents"].items():
        improvements = agent_info.get("improvements", [])
        recent = improvements[-7:] if len(improvements) >= 7 else improvements
        agent_data.append({
            "agent": agent_name,
            "xp": agent_info.get("xp", 0),
            "level": agent_info.get("level", 1),
            "recent_activity": recent,
        })

    books_live = BRAIN["monthly_stats"].get("total_books_live", 0)
    top_niches = BRAIN.get("top_niches", [])[:5]
    writing_tips = BRAIN.get("writing_improvements", [])[:5]

    prompt = f"""
You are the HR Director of VisionX Books, a KDP publishing automation empire.
Today is {TODAY} (Sunday — weekly review day).

AGENT PERFORMANCE DATA:
{json.dumps(agent_data, indent=2)}

EMPIRE STATUS:
- Total books live: {books_live}
- Top niches: {json.dumps(top_niches)}
- Writing improvements discovered: {json.dumps(writing_tips)}

YOUR TASK: Review each agent and recommend specific upgrades.
Respond ONLY in valid JSON:
{{
  "weekly_grade": "A/B/C/D",
  "empire_health": "Excellent/Good/Fair/Poor",
  "agent_reviews": [
    {{
      "agent": "agent_name",
      "grade": "A",
      "strength": "what this agent does well",
      "weakness": "what needs improvement",
      "upgrade_action": "specific change to make this agent better next week"
    }}
  ],
  "team_wins": ["win 1", "win 2"],
  "team_improvements_needed": ["improvement 1", "improvement 2"],
  "hr_recommendations": ["recommendation 1", "recommendation 2"],
  "next_week_focus": "One sentence strategic focus for next week"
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

def run_hr_agent():
    print(f"[HR] Running weekly performance review — {TODAY}")

    evaluation = evaluate_agents()

    # Apply level upgrades based on XP
    for agent_name, agent_info in SKILLS["agents"].items():
        xp = agent_info.get("xp", 0)
        new_level = 1 + (xp // 50)  # Level up every 50 XP
        if new_level > agent_info.get("level", 1):
            SKILLS["agents"][agent_name]["level"] = new_level
            print(f"[HR] 🎉 LEVEL UP: {agent_name} → Level {new_level}")

    SKILLS["last_updated"] = TODAY
    with open("brain/skills.json", "w") as f:
        json.dump(SKILLS, f, indent=2)

    # Save HR review
    hr_log_path = "brain/hr_reviews.json"
    hr_log = []
    if os.path.exists(hr_log_path):
        with open(hr_log_path) as f:
            hr_log = json.load(f)

    hr_log.append({
        "date": TODAY,
        "grade": evaluation.get("weekly_grade", "B"),
        "empire_health": evaluation.get("empire_health", "Good"),
        "team_wins": evaluation.get("team_wins", []),
        "improvements_needed": evaluation.get("team_improvements_needed", []),
        "next_week_focus": evaluation.get("next_week_focus", ""),
        "agent_reviews": evaluation.get("agent_reviews", []),
    })
    hr_log = hr_log[-52:]  # Keep 1 year of reviews

    with open(hr_log_path, "w") as f:
        json.dump(hr_log, f, indent=2)

    # Update brain with HR insights
    BRAIN["strategy_notes"] = evaluation.get("hr_recommendations", [])
    BRAIN["agent_skill_levels"]["hr_agent"] = min(10, BRAIN["agent_skill_levels"]["hr_agent"] + 0.1)
    BRAIN["last_updated"] = TODAY
    with open("brain/brain.json", "w") as f:
        json.dump(BRAIN, f, indent=2)

    # Update HR agent skills
    SKILLS["agents"]["hr_agent"]["xp"] += 15
    SKILLS["agents"]["hr_agent"]["improvements"].append(
        f"{TODAY}: Weekly review — Grade {evaluation.get('weekly_grade', 'B')}, "
        f"Health: {evaluation.get('empire_health', 'Good')}"
    )
    with open("brain/skills.json", "w") as f:
        json.dump(SKILLS, f, indent=2)

    print(f"[HR] ✅ Weekly Grade: {evaluation.get('weekly_grade', 'B')}")
    print(f"[HR] ✅ Empire Health: {evaluation.get('empire_health', 'Good')}")
    print(f"[HR] ✅ Next Week Focus: {evaluation.get('next_week_focus', '')}")
    print(f"[HR] ✅ Team Wins: {evaluation.get('team_wins', [])}")

if __name__ == "__main__":
    run_hr_agent()
