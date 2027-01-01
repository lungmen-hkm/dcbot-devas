import os
import time
import requests
from config import TOKEN, SCHOLARSHIP_CHANNEL_ID, EXCHANGE_CHANNEL_ID, SCHOLARSHIP_HISTORY_FILE, EXCHANGE_HISTORY_FILE

HEADERS = {"Authorization": f"Bot {TOKEN}"}


def purge_channel(channel_id):
    if not channel_id or "ISI_ID" in channel_id:
        return
    url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=100"
    res = requests.get(url, headers=HEADERS, timeout=15)
    if res.status_code != 200:
        print(f"Gagal ambil pesan di {channel_id}: {res.text}")
        return

    messages = res.json()
    print(f"Menghapus {len(messages)} pesan di channel {channel_id}...")
    for msg in messages:
        del_url = f"https://discord.com/api/v10/channels/{channel_id}/messages/{msg['id']}"
        requests.delete(del_url, headers=HEADERS, timeout=10)
        time.sleep(0.6)  # Jeda aman biar gak kena rate limit Discord


if __name__ == "__main__":
    purge_channel(SCHOLARSHIP_CHANNEL_ID)
    if EXCHANGE_CHANNEL_ID != SCHOLARSHIP_CHANNEL_ID:
        purge_channel(EXCHANGE_CHANNEL_ID)

    for f in [SCHOLARSHIP_HISTORY_FILE, EXCHANGE_HISTORY_FILE]:
        if os.path.exists(f):
            os.remove(f)
    print("Channel bersih & riwayat JSON sudah di-reset!")
