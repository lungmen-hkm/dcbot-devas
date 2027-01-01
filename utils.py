import json
import os
import re
import requests
import urllib3
from bs4 import BeautifulSoup
from config import TOKEN, HEADERS

# Matiin warning SSL pas fallback verify=False dipake
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def load_history(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_history(filepath, seen_urls):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(list(seen_urls), f, indent=2)


def fetch_url(url):
    try:
        res = requests.get(url, headers=HEADERS, timeout=20)
    except requests.exceptions.SSLError:
        # Fallback kalau sertifikat SSL web target bermasalah/mismatch
        res = requests.get(url, headers=HEADERS, timeout=20, verify=False)
    res.raise_for_status()
    return res


def clean_html(raw_html):
    return BeautifulSoup(raw_html, "html.parser").get_text(" ", strip=True)


def extract_structured_details(title, raw_text, source_name):
    text = re.sub(r"\s+", " ", raw_text).strip()

    # 1. Cari Penyelenggara / Host
    organizer = source_name
    org_patterns = [
        r"(?:Host Institution|Organizer|Offered by|Penyelenggara|Oleh)\s*[:\-]\s*([^.;\n]+)",
        r"(?:offered by|funded by|hosted by|diselenggarakan oleh)\s+([A-Z][A-Za-z0-9\s,&\-]{3,60})",
    ]
    for pat in org_patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            organizer = m.group(1).strip(" .,-")
            break

    # 2. Cari Deadline / Batas Pendaftaran
    deadline = "Cek detail di link"
    dl_patterns = [
        r"(?:Annual deadline|Application deadline|Deadline|Batas pendaftaran|Tutup pendaftaran)\s*[:\-]?\s*([A-Za-z0-9\s,/\-]{4,40})",
        r"(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Mei|Jun|Jul|Aug|Agu|Sep|Oct|Okt|Nov|Dec|Des)[a-z]*\s+202\d)",
    ]
    for pat in dl_patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            deadline = m.group(1).strip(" .,-")
            break

    # 3. Cari Target Peserta / Dapat diikuti oleh
    eligibility = []
    lower_all = f"{title} {text}".lower()
    if any(k in lower_all for k in ["high school", "sma", "smk", "ma", "pelajar", "teen", "pre-university"]):
        eligibility.append("Pelajar SMA/Sederajat")
    if any(k in lower_all for k in ["undergraduate", "bachelor", "s1", "sarjana"]):
        eligibility.append("Calon Mahasiswa / S1")
    if any(k in lower_all for k in ["developing countries", "international students", "indonesia", "all nationalities"]):
        eligibility.append("Pelajar Internasional (Termasuk Indonesia)")

    elig_text = ", ".join(eligibility) if eligibility else "Pelajar / Mahasiswa (cek syarat di link)"

    formatted = (
        f"**Judul:**\n{title}\n\n"
        f"**Penyelenggara:**\n{organizer}\n\n"
        f"**Deadline:**\n{deadline}\n\n"
        f"**Dapat diikuti oleh:**\n{elig_text}"
    )
    return formatted


def send_discord_embed(channel_id, title, link, summary, footer_text, color=0x1E1E2E):
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages"
    headers = {
        "Authorization": f"Bot {TOKEN}",
        "Content-Type": "application/json",
    }

    source_name = footer_text.split("•")[1].strip() if "•" in footer_text else "Official Source"
    structured_desc = extract_structured_details(title, summary, source_name)

    payload = {
        "embeds": [
            {
                "title": f"Buka Halaman Pendaftaran ({title[:180]})",
                "url": link,
                "description": structured_desc,
                "color": color,
                "footer": {"text": footer_text},
            }
        ]
    }
    res = requests.post(url, headers=headers, json=payload, timeout=15)
    res.raise_for_status()
