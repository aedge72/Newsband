# NewsBand

A persistent, always-on-top desktop banner that displays live, categorized, sentiment-tagged news headlines.

## Features

- **Always-on-top banner** at the bottom or top of your screen
- **Dual news sources**: TheNewsAPI + Google News RSS (free, unlimited)
- **Categorized news** (Business, Technology, Science, Health, Entertainment, Sports, Global)
- **Sentiment color-coding** (Orange: negative, Grey: neutral, Blue: positive)
- **Click-through** to original articles
- **Auto-rotation** of headlines
- **Pause/Resume** functionality
- **System tray** integration
- **Customizable settings** (categories, keywords, refresh interval, appearance)

## Quick Start

### 1. Set up the virtual environment

```powershell
cd "C:\Users\aedge\OneDrive\Python Code - Personal\CODE FOLDERS\News_banner"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API keys

Create a `.env` file in the project root (or edit the existing one) with your API keys:

```
NEWSAPI_KEY=your_thenewsapi_key_here
OPENAI_API_KEY=your_openai_key_here
```

**Get your API keys:**
- TheNewsAPI: https://www.thenewsapi.com/ (free tier available)
- OpenAI: https://platform.openai.com/api-keys

### 3. Run the application

```powershell
python main.py
```

## Usage

### Banner Controls
- **Left-click** on a headline to open the article in your browser
- **Hover** over a headline to pause rotation and see the description
- **Right-click** for context menu (Pause, Settings, Quit)
- **◀ ▶ arrows** to manually navigate headlines

### System Tray
- **Click** the tray icon menu for quick access to controls
- Show/Hide Banner
- Pause (30 min / 1 hour)
- Settings
- Quit

### Settings
Access via right-click menu or system tray:

- **Sources & Topics**: Select categories and add keywords
- **Appearance**: Banner position, size, and theme
- **Refresh**: News refresh interval and headline rotation speed
- **AI & Sentiment**: Toggle AI sentiment analysis, hide negative news

## File Structure

```
News_banner/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── .env                    # API keys (create this file)
├── .gitignore
├── config/
│   └── settings.py         # Settings management
├── services/
│   ├── news_service.py     # NewsAPI integration
│   ├── sentiment_service.py # OpenAI sentiment analysis
│   └── article_store.py    # Article cache
├── models/
│   └── article.py          # Article data model
├── ui/
│   ├── banner.py           # Main banner window
│   ├── settings_window.py  # Settings dialog
│   └── tray_icon.py        # System tray
└── assets/
    └── icons/              # Icon assets
```

## Troubleshooting

**"Unable to fetch news"**
- Check that your TheNewsAPI key is correctly set in `.env`
- Verify your internet connection
- TheNewsAPI free tier has daily request limits

**"No OpenAI sentiment analysis"**
- If OpenAI key is not configured, the app falls back to keyword-based sentiment detection
- This is functional but less accurate than AI analysis

**Banner doesn't appear**
- Check if the app is running (look for system tray icon)
- Right-click tray icon and select "Show/Hide Banner"

## Requirements

- Python 3.11+
- Windows 10/11
- Internet connection for news fetching

