"""
Sheets Agent - VisionX BookForge AI
Runs daily at 12 PM. Syncs all book data, niche data,
agent performance, and brain logs to Google Sheets dashboard.
"""

import json
import os
import datetime
import gspread
from google.oauth2.service_account import Credentials

with open("config.json") as f:
    CONFIG = json.load(f)

with open("brain/brain.json") as f:
    BRAIN = json.load(f)

with open("brain/niches.json") as f:
    NICHES = json.load(f)

with open("brain/competitor_data.json") as f:
    COMPETITOR = json.load(f)

with open("brain/skills.json") as f:
    SKILLS = json.load(f)

TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
SPREADSHEET_NAME = CONFIG["google_sheets"]["spreadsheet_name"]

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_client():
    """Authenticate with Google Sheets."""
    creds_json = os.environ["GOOGLE_SHEETS_CREDS"]
    creds_dict = json.loads(creds_json)
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    return gspread.authorize(creds)

def get_or_create_sheet(spreadsheet, sheet_name, headers):
    """Get existing sheet or create new one with headers."""
    try:
        ws = spreadsheet.worksheet(sheet_name)
        return ws
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(headers))
        ws.append_row(headers)
        return ws

def sync_books_master(spreadsheet):
    """Sync master books list."""
    headers = ["Book ID", "Title", "Author", "Brand", "Type", "Niche",
               "Keywords", "eBook Price", "Print Price", "Platforms",
               "PDF", "EPUB", "Status", "Publish Date", "Category"]
    ws = get_or_create_sheet(spreadsheet, "Books Master", headers)

    # Load master log
    master_path = "books/master_publish_log.json"
    if not os.path.exists(master_path):
        print("[Sheets] ℹ️ No books to sync yet")
        return

    with open(master_path) as f:
        books = json.load(f)

    # Get existing IDs to avoid duplicates
    existing = ws.col_values(1)[1:]  # Skip header

    new_rows = []
    for book in books:
        if book.get("book_id") in existing:
            continue
        new_rows.append([
            book.get("book_id", ""),
            book.get("title", ""),
            book.get("author", ""),
            book.get("brand", ""),
            book.get("book_type", ""),
            book.get("niche", ""),
            ", ".join(book.get("keywords", [])[:3]),
            book.get("price_ebook", ""),
            book.get("price_print", ""),
            ", ".join(book.get("platforms", [])),
            "✅" if book.get("pdf_path") else "❌",
            "✅" if book.get("epub_path") else "❌",
            book.get("status", ""),
            book.get("publish_date", ""),
            book.get("kdp_category", ""),
        ])

    if new_rows:
        ws.append_rows(new_rows)
        print(f"[Sheets] ✅ Books Master: added {len(new_rows)} new books")

def sync_hot_niches(spreadsheet):
    """Sync niche research data."""
    headers = ["Niche", "Brand", "Score", "Competition", "Keywords", "Status", "Last Updated"]
    ws = get_or_create_sheet(spreadsheet, "Hot Niches", headers)

    # Clear and rewrite (niches update daily)
    ws.clear()
    ws.append_row(headers)

    rows = []
    for niche in NICHES["niches"]:
        rows.append([
            niche.get("name", ""),
            niche.get("brand", ""),
            niche.get("score", 0),
            niche.get("competition", ""),
            ", ".join(niche.get("keywords", [])[:3]),
            niche.get("status", ""),
            NICHES.get("last_updated", TODAY),
        ])

    if rows:
        ws.append_rows(rows)
        print(f"[Sheets] ✅ Hot Niches: {len(rows)} niches synced")

def sync_competitor_watch(spreadsheet):
    """Sync competitor intelligence."""
    headers = ["Category", "Competitor Title", "Price", "Rating", "Reviews", "Date Scraped"]
    ws = get_or_create_sheet(spreadsheet, "Competitor Watch", headers)

    rows = []
    for comp in COMPETITOR.get("competitors", [])[-50:]:
        rows.append([
            comp.get("category", ""),
            comp.get("title", "")[:100],
            comp.get("price", ""),
            comp.get("rating", ""),
            comp.get("reviews", ""),
            comp.get("scraped_date", TODAY),
        ])

    if rows:
        # Append only new (last batch)
        ws.append_rows(rows[-20:])
        print(f"[Sheets] ✅ Competitor Watch: {len(rows)} entries")

def sync_brain_log(spreadsheet):
    """Sync daily brain learning log."""
    headers = ["Date", "Agent", "Skill Level", "XP", "Improvements"]
    ws = get_or_create_sheet(spreadsheet, "Brain Log", headers)

    rows = []
    for agent_name, agent_data in SKILLS["agents"].items():
        rows.append([
            TODAY,
            agent_name.replace("_", " ").title(),
            agent_data.get("level", 1),
            agent_data.get("xp", 0),
            agent_data.get("improvements", [""])[-1] if agent_data.get("improvements") else "",
        ])

    ws.append_rows(rows)
    print(f"[Sheets] ✅ Brain Log: {len(rows)} agent records")

def sync_agent_performance(spreadsheet):
    """Sync agent performance scores."""
    headers = ["Date", "Agent", "XP", "Books Helped", "Notes"]
    ws = get_or_create_sheet(spreadsheet, "Agent Performance", headers)

    rows = []
    for agent_name, agent_data in SKILLS["agents"].items():
        improvements = agent_data.get("improvements", [])
        latest = improvements[-1] if improvements else "No activity yet"
        rows.append([
            TODAY,
            agent_name.replace("_", " ").title(),
            agent_data.get("xp", 0),
            BRAIN["monthly_stats"].get("total_books_live", 0),
            latest,
        ])

    ws.append_rows(rows)
    print(f"[Sheets] ✅ Agent Performance: updated")

def sync_revenue_tracker(spreadsheet):
    """Sync revenue tracking (placeholder until real earnings come in)."""
    headers = ["Month", "Platform", "Books Live", "Est. Monthly Revenue (₹)", "Notes"]
    ws = get_or_create_sheet(spreadsheet, "Revenue Tracker", headers)

    books_live = BRAIN["monthly_stats"].get("total_books_live", 0)
    # Conservative estimate: ₹50/book/month average
    est_revenue = books_live * 50

    row = [
        TODAY[:7],  # Year-Month
        "All Platforms",
        books_live,
        est_revenue,
        f"Auto-tracked by BookForge AI — {TODAY}"
    ]
    ws.append_row(row)
    print(f"[Sheets] ✅ Revenue Tracker: {books_live} books live, est ₹{est_revenue}/month")

def run_sheets_agent():
    print(f"[Sheets] Running Google Sheets sync — {TODAY}")

    try:
        client = get_client()

        # Get or create spreadsheet
        try:
            spreadsheet = client.open(SPREADSHEET_NAME)
            print(f"[Sheets] ✅ Connected to: {SPREADSHEET_NAME}")
        except gspread.SpreadsheetNotFound:
            spreadsheet = client.create(SPREADSHEET_NAME)
            spreadsheet.share(None, perm_type="anyone", role="reader")
            print(f"[Sheets] ✅ Created new spreadsheet: {SPREADSHEET_NAME}")

        sync_books_master(spreadsheet)
        sync_hot_niches(spreadsheet)
        sync_competitor_watch(spreadsheet)
        sync_brain_log(spreadsheet)
        sync_agent_performance(spreadsheet)
        sync_revenue_tracker(spreadsheet)

        sheet_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet.id}"
        print(f"\n[Sheets] ✅ Dashboard URL: {sheet_url}")

        # Save URL to brain
        BRAIN["dashboard_url"] = sheet_url
        BRAIN["last_updated"] = TODAY
        with open("brain/brain.json", "w") as f:
            json.dump(BRAIN, f, indent=2)

    except Exception as e:
        print(f"[Sheets] ❌ Error: {e}")

if __name__ == "__main__":
    run_sheets_agent()
