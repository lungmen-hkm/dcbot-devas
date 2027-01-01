import asyncio
import time
import xml.etree.ElementTree as ET
from config import (
    CHECK_INTERVAL,
    EXCHANGE_CHANNEL_ID,
    EXCHANGE_FEEDS,
    EXCHANGE_HISTORY_FILE,
    EXCHANGE_KEYWORDS,
)
from utils import (
    clean_html,
    fetch_url,
    load_history,
    save_history,
    send_discord_embed,
)


def run_exchange_sync():
    print("[MODUL 2: EXCHANGE] Mengecek feed pertukaran pelajar & camp...")
    seen_urls = load_history(EXCHANGE_HISTORY_FILE)
    new_found = 0

    for feed in EXCHANGE_FEEDS:
        source_name = feed["name"]
        try:
            res = fetch_url(feed["url"])
            root = ET.fromstring(res.content)
        except Exception as e:
            print(f"[MODUL 2 ERROR] Gagal ambil {source_name}: {e}")
            continue

        items = root.findall("./channel/item")
        for item in reversed(items):
            title = item.findtext("title", default="").strip()
            link = item.findtext("link", default="").strip()
            pub_date = item.findtext("pubDate", default="").strip()
            raw_desc = item.findtext("description", default="")

            if not link or link in seen_urls:
                continue

            summary = clean_html(raw_desc)
            full_text = f"{title} {summary}".lower()

            if any(kw in full_text for kw in EXCHANGE_KEYWORDS):
                print(f"[MODUL 2 MATCH] {title}")
                send_discord_embed(
                    EXCHANGE_CHANNEL_ID,
                    title,
                    link,
                    summary,
                    f"Exchange / Camp • {source_name} • {pub_date}",
                    color=0x2E8B57,
                )
                seen_urls.add(link)
                new_found += 1
                time.sleep(1.5)

    save_history(EXCHANGE_HISTORY_FILE, seen_urls)
    print(f"[MODUL 2: EXCHANGE] Selesai. {new_found} info baru dikirim.")


async def start_exchange_module():
    # Kasih jeda 25 detik di awal biar gak tabrakan sama Modul 1 pas startup
    await asyncio.sleep(25)
    while True:
        try:
            await asyncio.to_thread(run_exchange_sync)
        except Exception as e:
            print(f"[MODUL 2 CRITICAL] {e}")
        await asyncio.sleep(CHECK_INTERVAL)
