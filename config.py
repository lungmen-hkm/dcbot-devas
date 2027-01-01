import os

# --- DISCORD CREDENTIALS & IDs ---
TOKEN = os.environ.get("DISCORD_BOT_TOKEN") or "MTU4MDk0ODM0ODYyODc2Mjc5Nw.GayHjw.SfMgQJjArdaTVB3bePygmhMcGpsUEWPIYk92kY"
# --- Nice try kiddo, i already generate a new one
GUILD_ID = "1580760426759721063"
VOICE_CHANNEL_ID = "1580760428064145431"

# Pisahkan channel output (bisa disamakan kalau mau jadi satu)
SCHOLARSHIP_CHANNEL_ID = "1581118910453907536"
EXCHANGE_CHANNEL_ID = "1581098081665941617"

# --- GLOBAL SCRAPER SETTINGS ---
CHECK_INTERVAL = 3600 * 6  # Cek tiap 6 jam
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"
    }

DATA_DIR = os.environ.get("DATA_DIR", ".")

# --- MODUL 1: BEASISWA S1 ---
SCHOLARSHIP_HISTORY_FILE = os.path.join(DATA_DIR, "seen_scholarships.json")
SCHOLARSHIP_FEEDS = [
    {"name": "Scholars4Dev", "url": "https://www.scholars4dev.com/feed/"},
    {"name": "Indbeasiswa", "url": "https://indbeasiswa.com/feed"},
    {"name": "AfterSchoolAfrica", "url": "https://www.afterschoolafrica.com/feed/"},
]
SCHOLARSHIP_KEYWORDS = [
    "undergraduate",
    "bachelor",
    "bachelors",
    "high school",
    "s1",
    "sarjana",
    "sma",
]

# --- MODUL 2: PERTUKARAN PELAJAR & CAMP ---
EXCHANGE_HISTORY_FILE = os.path.join(DATA_DIR, "seen_exchanges.json")
EXCHANGE_FEEDS = [
    {"name": "Bina Antarbudaya", "url": "https://binaantarbudaya.or.id/feed/"},
    {"name": "Opportunities Corners", "url": "https://opportunitiescorners.com/feed/"},
    {"name": "Opportunity Desk", "url": "https://opportunitydesk.org/feed/"},
    {"name": "Youth Opportunities Hub", "url": "https://www.youthopportunitieshub.com/feed/"},
]
EXCHANGE_KEYWORDS = [
    "exchange",
    "youth exchange",
    "student exchange",
    "pertukaran",
    "summer camp",
    "summer school",
    "winter camp",
    "high school",
    "pre-university",
    "fully funded",
    "teen",
    "kl-yes",
    "yes program",
    "afs",
    "jenesys",
    "sakura science",
    "seleksi",
]                                                                       