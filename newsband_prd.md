
# Product Requirements Document (PRD)
**Product Name (working):** NewsBand  
**Owner:** You  
**Version:** v0.1 (MVP)

---

## 1. Product Overview

### 1.1 Problem Statement
Professionals often want to stay aware of global, business, and science news *as it happens* without constantly checking websites, phone apps, or email alerts. Traditional notification systems are interruptive (pop-ups, sounds) or require active polling (opening news sites), which breaks focus.

### 1.2 Product Concept
NewsBand is a **persistent, always-on-top banner** that sits at the bottom (or top) of the desktop screen and streams **live, categorized, sentiment-tagged news snippets**. Users choose categories and topics; the app periodically fetches and ranks new stories from global sources, applies AI for sentiment and labeling, and shows short headlines/snippets with:

- Color-coded background indicating sentiment (e.g., “bad” vs. “good” vs. neutral)  
- Small icon indicating category (business, global, science, etc.)  
- Click-through to the **original article** in the browser.

The goal: **ambient awareness** without pulling the user into doomscrolling.

### 1.3 Target Platforms (MVP assumption)
- **Desktop**:
  - Phase 1: Windows (Win 10/11)
  - Phase 2: macOS (Ventura+)

---

## 2. Goals & Non-Goals

### 2.1 Goals
1. Provide a **non-intrusive, glanceable news stream** overlay while the user works.
2. Allow **user-controlled topic and category selection** (business, global, science, etc.).
3. Use **AI sentiment detection** to color-code stories as:
   - Negative / concerning (e.g., orange)
   - Positive / uplifting (e.g., blue, purple, or pink)
   - Neutral (e.g., grey)
4. Allow users to **click a story** to open the original source in their browser.
5. Provide an **easy way to pause/disable the banner** without uninstalling the app.

### 2.2 Non-Goals (for MVP)
1. Full-text news reading inside the app (beyond short snippet).
2. Highly personalized recommendations based on user behavior/history.
3. Mobile app or web extension (future possibilities).
4. Deep social features (sharing stories, comments, etc.).
5. Fancy time-series analytics on news over time.

---

## 3. Users & Use Cases

### 3.1 Primary Personas

1. **The Information-Dense Professional (Core Persona)**  
   - Role: Investor, analyst, executive, researcher.  
   - Needs: Stay aware of global and business events without losing focus on main work.  
   - Pain point: Opening news sites = distraction rabbit hole.

2. **The Knowledge Worker / Academic**  
   - Role: Scientist, academic, policy analyst.  
   - Needs: Track science and global policy news in background.  
   - Pain point: Misses important developments because they don’t check news often.

### 3.2 Core Use Cases

1. **Quick Awareness While Working**
   - User is in Excel/IDE/PowerPoint.
   - Banner quietly scrolls headlines like “Central bank announces rate hike…” (orange for negative macro, calculator icon for business).
   - They notice a critical item, click to open original article, then return to work.

2. **Configuring Topics**
   - User opens settings.
   - Selects categories: Business, Global, Science.
   - Adds keyword filters: “credit markets,” “AI regulation,” “energy transition.”
   - Adjusts polling interval (e.g., every 10 minutes).

3. **Sentiment-Based Filtering**
   - User chooses to **hide highly negative** stories or to emphasize them.
   - For example, they want “only major negative headlines” to be orange with slightly larger text or subtle animation.

4. **Temporary Focus Mode**
   - User right-clicks the banner.
   - Chooses “Pause for 1 hour” or “Hide until tomorrow.”
   - No new news shown until resumed.

---

## 4. User Stories (MVP)

1. As a **user**, I want a **thin banner pinned to the bottom** of my screen so that I can see news without losing workspace area.
2. As a **user**, I want to **select categories** (Business, Global, Science, Tech, Markets, etc.) so that I only see relevant news.
3. As a **user**, I want to **add custom keywords** (e.g., “private credit”, “ECB”) to prioritize stories related to my interests.
4. As a **user**, I want each story to have an **icon indicating category** (e.g., calculator for business, atom/atom symbol for science) so I can visually parse content quickly.
5. As a **user**, I want each story’s **background/left border color to reflect sentiment** (positive/negative/neutral) so I can judge tone at a glance.
6. As a **user**, I want to **click a story to open the original source** in my browser so I can read more detail.
7. As a **user**, I want the app to **refresh stories automatically at a configurable interval** (e.g., 5–30 minutes) so I’m up to date but not overwhelmed.
8. As a **user**, I want to **temporarily hide/pause** the banner without quitting the app, for deep work.
9. As a **user**, I want **basic controls via right-click** (pause, settings, quit) so I can manage behavior quickly.

---

## 5. Experience & UX / UI Requirements

### 5.1 Layout

**Banner Position & Behavior**
- Default position: bottom of primary monitor.
- Height: ~40–60px (configurable).
- Always-on-top BUT:
  - Should **not** intercept clicks on underlying windows outside its own area.
  - Should not obscure OS taskbar/dock; sits just above where possible (or user can configure overlay vs above).

**Content within Banner (Single Item View)**  
Each “news card” displayed in the banner includes:
- **Sentiment color**:
  - Background or left border bar:
    - Negative: orange (or red-orange)
    - Positive: blue/purple/pink (choose one consistent palette; MVP can be simple)
    - Neutral: grey
- **Category icon** on left:
  - Business: calculator or bar chart icon
  - Global news: globe icon
  - Science: atom/flask icon
  - Tech: chip icon
  - Markets: line chart icon
- **Publisher + Timestamp** in small text: e.g., “Reuters · 5m ago”.
- **Headline snippet** (max 1 line, trunc with “…”). Optional short summary as hover tooltip.

**Scrolling Behavior**
- Option A (Simplest MVP):
  - Banner shows **one headline at a time**, with left/right arrows or auto-rotation every X seconds.
- Option B:
  - Horizontal ticker that slowly scrolls through multiple headlines.

For MVP, pick **Option A** (single headline, auto-rotating) to keep implementation simpler.

### 5.2 Interactions

- **Click (left click)**:
  - On headline/title area → opens system default browser to original article URL.
- **Hover**:
  - Shows tooltip with slightly longer summary (e.g., 150–200 chars).
- **Right-click on banner**:
  - Context menu:
    - “Pause for 30 minutes”
    - “Pause for 1 hour”
    - “Resume”
    - “Open Settings”
    - “Quit”
- **Settings Window**:
  - Tabs:
    1. **Sources & Topics**
    2. **Appearance**
    3. **Refresh & Performance**
    4. **AI & Sentiment**

#### Settings: Sources & Topics
- Categories (checkboxes):
  - [ ] Global / World
  - [ ] Business / Markets
  - [ ] Science
  - [ ] Technology
  - [ ] Politics (optional, can be toggled off by default)
- Keywords (text field with “+ Add keyword”):
  - E.g., “private credit”, “inflation”, “ECB”
- Option: “**Prioritize stories matching my keywords**.”

#### Settings: Appearance
- Position: [Bottom / Top] of screen.
- Size: [Small / Medium / Large].
- Theme:
  - Light / Dark.
- Sentiment color scheme:
  - Predefined palettes (user picks one; mapping remains consistent).

#### Settings: Refresh & Performance
- Refresh interval: slider or dropdown: [5, 10, 15, 30] minutes.
- Max number of new stories per refresh (e.g., 20).
- Option: “**Show only top X stories per refresh**” based on some ranking.

#### Settings: AI & Sentiment
- Toggle: “Use AI sentiment classification [On/Off]”.
- If off → fallback to simple rules (e.g., using keywords “crash, crisis, default” etc., or leaving as neutral).
- Option: “Hide highly negative stories” (for mood management).

---

## 6. Functional Requirements

### 6.1 News Ingestion & Aggregation

- **FR-1**: The system shall connect to at least one news API (e.g., NewsAPI-like source, or public RSS feeds) to fetch headlines and metadata.
- **FR-2**: The system shall fetch news at the user-defined interval (default: 10 minutes).
- **FR-3**: The system shall **deduplicate stories** based on normalized URL or title hashes.
- **FR-4**: The system shall store a short buffer of recent stories locally (e.g., last 200) to avoid re-showing them too frequently.

### 6.2 Filtering and Categorization

- **FR-5**: The system shall map each story into one or more **categories**:
  - Global, Business, Science, Technology, Markets, Politics, Other.
- **FR-6**: Category mapping rules:
  - Use source category metadata when available.
  - Fallback to AI classifier based on headline + description.
- **FR-7**: The system shall filter stories based on user-selected categories.
- **FR-8**: The system shall boost or filter stories based on user-defined **keywords** (presence in title/summary).

### 6.3 AI / Sentiment

- **FR-9**: For each story, the system shall compute sentiment using AI:
  - Inputs: title, description (and optionally first few paragraphs when available).
  - Output: discrete sentiment classes: `{NEGATIVE, NEUTRAL, POSITIVE}`.
- **FR-10**: Sentiment class shall determine the **color** applied.
- **FR-11**: If AI sentiment service is unavailable:
  - Fallback: mark as `NEUTRAL` (grey) or apply simple keyword-based heuristic.
- **FR-12**: Option: “Hide highly negative”. If enabled, stories with `NEGATIVE` sentiment shall not be displayed (or less frequently displayed, depending on implementation).

### 6.4 UI Rendering & Rotation

- **FR-13**: The banner shall always be visible unless:
  - User explicitly pauses/hides it, or
  - The app is closed.
- **FR-14**: The banner shall auto-rotate stories every N seconds (default: 10).
- **FR-15**: When a user hovers, rotation is paused until hover ends.
- **FR-16**: On click, a new browser tab/window opens the article URL.

### 6.5 Settings & Persistence

- **FR-17**: User configuration (categories, keywords, refresh interval, theme, sentiment options) shall be **persisted locally** so preferences survive app restarts.
- **FR-18**: The app shall **start minimized to tray** (optional) with banner active or inactive depending on last state.
- **FR-19**: The user can restore/open the Settings UI from:
  - System tray icon (Windows) / menu bar icon (macOS).
  - Right-click context menu on the banner.

---

## 7. Data Model (Conceptual)

### 7.1 Article Object

```text
Article {
  id: string             // hash of source + URL
  title: string
  description: string
  url: string
  source_name: string    // e.g., "Reuters"
  published_at: datetime
  category_raw: string   // from source, if available
  category_mapped: enum  // GLOBAL, BUSINESS, SCIENCE, TECH, MARKETS, POLITICS, OTHER
  sentiment: enum        // NEGATIVE, NEUTRAL, POSITIVE
  sentiment_confidence: float (0–1)
  keywords_matched: [string]
}
```

### 7.2 User Settings

```text
UserSettings {
  categories_enabled: [enum]
  keywords: [string]
  refresh_interval_minutes: int
  rotation_interval_seconds: int
  banner_position: enum  // TOP | BOTTOM
  banner_size: enum      // SMALL | MEDIUM | LARGE
  theme: enum            // LIGHT | DARK
  sentiment_enabled: bool
  hide_negative: bool
}
```

---

## 8. AI / ML Requirements

### 8.1 Sentiment Model

- **Input**:
  - `title`, `description` (and optionally first paragraph).
- **Output**:
  - Label: `NEGATIVE`, `NEUTRAL`, `POSITIVE`.
  - Confidence score (0–1).

### 8.2 Category Model (if needed)

If source does not provide reliable category metadata:

- **Input**:
  - `title`, `description`.
- **Output**:
  - Category label (GLOBAL, BUSINESS, SCIENCE, etc.).

### 8.3 Latency & Performance

- Per-story AI processing target: **< 300ms** (batch when possible).
- For each refresh cycle:
  - Fetch headlines first, then process in background.
  - UI can start showing previously processed stories while new ones are being analyzed.

### 8.4 Architecture Options (Implementation Detail, but Included for Planning)

- Option A: **Cloud AI API** (OpenAI or similar) called from the client or from a lightweight backend.
- Option B: Local model (if privacy/offline is a priority), but this adds complexity.

For MVP, assume **cloud AI**.

---

## 9. Non-Functional Requirements (NFRs)

### 9.1 Performance

- CPU overhead low enough not to disturb normal work:
  - Idle mode: near-zero CPU.
  - Refresh bursts: manageable (short spikes ok).
- Memory: target < 300 MB for the client app under normal use.

### 9.2 Reliability

- If news sources/APIs fail, app should:
  - Display a brief “Unable to fetch news” message in banner.
  - Retry after next interval; no crashes.

### 9.3 Security & Privacy

- Minimal PII: app does not need user identity beyond optional crash reports/analytics.
- Store settings locally, encrypted if possible.
- Respect **news providers’ terms of service**:
  - Use official APIs/RSS feeds; no aggressive scraping beyond ToS.
  - Don’t store full articles if ToS forbids it; only short snippets.

### 9.4 Compatibility

- MVP: Windows 10/11.
- Future: macOS.

---

## 10. Analytics & Telemetry (Optional for MVP)

Nice-to-have (but can be phase 2):

- Number of active users.
- Click-through rate on headlines.
- Most used categories.
- Errors (API failures, AI failures).

Data should be anonymous/aggregated.

---

## 11. Risks & Open Questions

### 11.1 Risks

1. **Source Dependence & Licensing**
   - Need viable news APIs with reasonable cost and licensing.
2. **Cognitive Load**
   - Even a subtle banner might be distracting; need good defaults.
3. **Sentiment Accuracy**
   - AI sentiment can misclassify nuance (e.g., “Markets rebound after crisis”).
   - Must be “good enough,” not perfect.

### 11.2 Open Questions (You can decide later)

1. **Source Strategy**
   - Which specific news providers/API(s) to use for MVP?
   - Single aggregator vs multiple.
2. **Granularity of Topics**
   - Are custom **topic feeds** (e.g., “healthcare M&A”) needed early or can they be just keywords?
3. **Enterprise vs Personal**
   - Is this primarily a personal tool, or do you envision enterprise deployment (e.g., to a whole investment team)?
   - This affects authentication, centralized configuration, etc.
4. **Offline Mode**
   - Should the banner do anything useful when offline (e.g., show cached recent headlines)?

---

## 12. MVP Definition (What’s in v0.1)

**Included:**
- Windows desktop app with:
  - Persistent banner at bottom.
  - Fetches global/business/science/tech news via at least one API.
  - User can enable/disable categories.
  - User can add keywords.
  - Sentiment analysis (cloud AI) → maps to 3 colors.
  - Category icons (business/global/science/tech).
  - Clickthrough to source.
  - Settings: refresh interval, position, size, theme.
  - Pause/resume via right-click.

**Excluded (future):**
- macOS client.
- Advanced personalization.
- Complex animations or multi-row ticker.
- Deep offline support.
- Admin/enterprise control panel.
