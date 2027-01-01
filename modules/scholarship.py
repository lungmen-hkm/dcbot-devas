import asyncio
import time
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from config import (
    CHECK_INTERVAL,
    SCHOLARSHIP_CHANNEL_ID,
    SCHOLARSHIP_FEEDS,
    SCHOLARSHIP_HISTORY_FILE,
    SCHOLARSHIP_KEYWORDS,
)
from utils import (
    clean_html,
    fetch_url,
    load_history,
    save_history,
    send_discord_embed,
)


def is_hub_page(title, url):
    hub_markers = [
        "new scholarships in",
        "top 10",
        "top 15",
        "top 20",
        "scholarship list",
        "scholarships in",
    ]
    combined = f"{title} {url}".lower()
    return any(marker in combined for marker in hub_markers)


def get_card_text(a_tag):
    curr = a_tag.parent
    for _ in range(4):
        if curr is None:
            break
        txt = curr.get_text(" ", strip=True)
        if len(txt) > len(a_tag.get_text(strip=True)) + 40 and len(txt) < 1200:
            return txt
        curr = curr.parent
    return a_tag.get_text(" ", strip=True)


def extract_from_hub(hub_url):
    extracted = []
    seen_in_hub = set()
    try:
        res = fetch_url(hub_url)
    except Exception as e:
        print(f"[MODUL 1 - HUB ERROR] Gagal buka {hub_url}: {e}")
        return extracted

    soup = BeautifulSoup(res.text, "html.parser")
    for junk in soup.find_all(["aside", "nav", "footer"]):
        junk.decompose()

    for div in soup.find_all("div", class_=lambda c: c and any(x in c.lower() for x in ["sidebar", "widget", "related"])):
        div.decompose()

    main_content = soup.find("main") or soup.find("article") or soup.body
    if not main_content:
        return extracted

    for a_tag in main_content.find_all("a", href=True):
        sub_title = a_tag.get_text(" ", strip=True)
        sub_link = a_tag["href"].strip()

        if (
            len(sub_title) < 12
            or not sub_link.startswith("http")
            or "scholars4dev.com" not in sub_link
            or "/category/" in sub_link
            or sub_link.rstrip("/") == hub_url.rstrip("/")
            or sub_link in seen_in_hub
        ):
            continue

        seen_in_hub.add(sub_link)
        sub_summary = get_card_text(a_tag)
        extracted.append((sub_title, sub_link, sub_summary))

    return extracted


def run_scholarship_sync():
    print("[MODUL 1: BEASISWA] Mengecek feed...")
    seen_urls = load_history(SCHOLARSHIP_HISTORY_FILE)
    new_found = 0

    for feed in SCHOLARSHIP_FEEDS:
        source_name = feed["name"]
        try:
            res = fetch_url(feed["url"])
            root = ET.fromstring(res.content)
        except Exception as e:
            print(f"[MODUL 1 ERROR] Gagal ambil {source_name}: {e}")
            continue

        items = root.findall("./channel/item")
        for item in reversed(items):
            title = item.findtext("title", default="").strip()
            link = item.findtext("link", default="").strip()
            pub_date = item.findtext("pubDate", default="").strip()
            raw_desc = item.findtext("description", default="")

            if not link or link in seen_urls:
                continue

            if "scholars4dev.com" in link and is_hub_page(title, link):
                print(f"[MODUL 1] Menggali hub page: {title}")
                for sub_title, sub_link, sub_summary in extract_from_hub(link):
                    if sub_link in seen_urls:
                        continue
                    if any(kw in f"{sub_title} {sub_summary}".lower() for kw in SCHOLARSHIP_KEYWORDS):
                        print(f"  -> [MATCH] {sub_title}")
                        send_discord_embed(
                            SCHOLARSHIP_CHANNEL_ID,
                            sub_title,
                            sub_link,
                            sub_summary,
                            f"Beasiswa S1 • {source_name} • {pub_date}",
                            color=0x2B5B84,
                        )
                        seen_urls.add(sub_link)
                        new_found += 1
                        time.sleep(1.5)
                seen_urls.add(link)
                continue

            summary = clean_html(raw_desc)
            if any(kw in f"{title} {summary}".lower() for kw in SCHOLARSHIP_KEYWORDS):
                print(f"[MODUL 1 MATCH] {title}")
                send_discord_embed(
                    SCHOLARSHIP_CHANNEL_ID,
                    title,
                    link,
                    summary,
                    f"Beasiswa S1 • {source_name} • {pub_date}",
                    color=0x2B5B84,
                )
                seen_urls.add(link)
                new_found += 1
                time.sleep(1.5)

    save_history(SCHOLARSHIP_HISTORY_FILE, seen_urls)
    print(f"[MODUL 1: BEASISWA] Selesai. {new_found} info baru dikirim.")


async def start_scholarship_module():
    await asyncio.sleep(8)
    while True:
        try:
            await asyncio.to_thread(run_scholarship_sync)
        except Exception as e:
            print(f"[MODUL 1 CRITICAL] {e}")
        await asyncio.sleep(CHECK_INTERVAL)
