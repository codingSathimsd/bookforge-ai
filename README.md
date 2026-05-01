# 📚 BookForge AI — VisionX KDP Publishing Empire

> Fully automated Amazon KDP book publishing system.
> Generates, formats & publishes 35+ books/month across multiple platforms.
> Zero manual work after setup.

---

## 🏛️ Brand Architecture

| Brand | Category | Pen Name |
|---|---|---|
| 📖 StoryNest Kids | Kids Story Books | Lily Meadows |
| 🎨 ColorBurst Books | Coloring Books | Art Studio Press |
| 📓 ScholarEdge | Notebooks + Class Books | Scholar Press |
| 🧘 MindSpace Journals | Journals + Planners + Activity | Calm Pages Co. |
| 💡 WiseLeaf Press | Non-Fiction (Parenting, Finance) | Dr. Rohan Mehta |

---

## ⚙️ Daily Automation Schedule (IST)

| Time | Agent | Job |
|---|---|---|
| 6:00 AM | 📊 Market Research | Scrape Amazon BSR, find hot niches |
| 7:00 AM | 🕵️ Competitor Spy | Reverse-engineer top sellers |
| 8:00 AM | ✍️ Content Writer | Generate 7 books (all categories) |
| 9:00 AM | 🎨 Cover Designer | Create KDP-compliant covers |
| 10:00 AM | 📦 Publisher | Convert to PDF + EPUB |
| 12:00 PM | 📊 Sheets Sync | Update Google Sheets dashboard |
| 11:00 PM | 🧠 Trainer | 360° learning — news + trends |
| **Monday** | 👑 CEO | Set weekly strategy |
| **Sunday** | 👩‍💼 HR | Review agents + level upgrades |

---

## 🚀 SETUP INSTRUCTIONS

### Step 1 — Create GitHub Repository

1. Go to [github.com](https://github.com) → New Repository
2. Name it: `bookforge-ai`
3. Set to **Private**
4. Do NOT add README (we have one)
5. Click **Create Repository**

---

### Step 2 — Upload This Code

1. Download the ZIP file provided
2. Extract it
3. Upload ALL files to your new GitHub repo
4. Make sure folder structure is maintained exactly

---

### Step 3 — Add GitHub Secrets

Go to your repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

Add these secrets one by one:

| Secret Name | Where to get it |
|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com) → Get API Key (Free) |
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) → API Keys (Free) |
| `GOOGLE_SHEETS_CREDS` | See Step 4 below |

---

### Step 4 — Google Sheets Setup (Free)

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create new project: `BookForge AI`
3. Enable **Google Sheets API** and **Google Drive API**
4. Go to **Credentials** → Create **Service Account**
5. Name it: `bookforge-sheets`
6. Click the service account → **Keys** → **Add Key** → **JSON**
7. Download the JSON file
8. Copy the ENTIRE contents of the JSON file
9. Paste it as the value for secret `GOOGLE_SHEETS_CREDS`

The system will auto-create the spreadsheet named **"BookForge AI Dashboard"** on first run.

---

### Step 5 — Enable GitHub Actions

1. Go to your repo → **Actions** tab
2. Click **"I understand my workflows, enable them"**
3. That's it — workflows run automatically on schedule

---

### Step 6 — First Run (Manual Trigger)

To test immediately without waiting for schedule:

1. Go to **Actions** tab
2. Click **"01 - Market Research Agent"**
3. Click **"Run workflow"** → **Run workflow**
4. Wait for it to complete
5. Repeat for workflows 02, 03, 04, 05, 06 in order

After first run, everything runs automatically forever. ✅

---

## 📊 Monitoring Your Empire

After Sheets sync runs, open your Google Sheets dashboard:
- **Books Master** — every book published
- **Hot Niches** — trending opportunities
- **Competitor Watch** — competitor intelligence
- **Brain Log** — what the AI learned today
- **Agent Performance** — team skill levels
- **Revenue Tracker** — earnings estimate

---

## 📚 Publishing to Platforms

The system generates ready-to-upload PDF and EPUB files.
Download them from **GitHub Actions → Artifacts** after each run.

**Amazon KDP:**
- Go to [kdp.amazon.com](https://kdp.amazon.com)
- Click **"+ Paperback"** or **"+ Kindle eBook"**
- Use the metadata from `books/drafts/{book_id}_metadata.json`
- Upload the PDF/EPUB from artifacts

**Google Play Books:**
- Go to [play.google.com/books/publish](https://play.google.com/books/publish)
- Upload EPUB files

**Draft2Digital:**
- Go to [draft2digital.com](https://draft2digital.com)
- Upload EPUB — they distribute to Smashwords + 40 other stores

---

## 🧠 Self-Learning Brain

The `brain/` folder contains the AI team's memory:
- `brain.json` — master memory, updated daily
- `niches.json` — hot niches database
- `strategy.json` — CEO weekly plan
- `competitor_data.json` — competitor intelligence
- `skills.json` — agent skill levels (they level up!)

Every day the system gets smarter. By Month 3, it knows exactly what sells.

---

## 💰 Revenue Timeline

| Month | Books Live | Est. Monthly (₹) |
|---|---|---|
| 1 | 35 | ₹1,750 |
| 3 | 100+ | ₹5,000+ |
| 6 | 200+ | ₹10,000+ |
| 9 | 350+ | ₹25,000+ |
| 12 | 500+ | ₹50,000–₹2,00,000 |

*Natural SEO growth — no paid marketing needed.*

---

## 🔑 GitHub Secrets Reference

```
GEMINI_API_KEY         → Gemini AI (content + brain)
GROQ_API_KEY           → Groq AI (fast fallback)
GOOGLE_SHEETS_CREDS    → Dashboard sync (JSON string)
```

---

Built by **VisionX Group** 🚀
