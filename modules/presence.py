import asyncio
import json
import websockets
from config import TOKEN, GUILD_ID, VOICE_CHANNEL_ID


async def start_presence_module():
    uri = "wss://gateway.discord.gg/?v=10&encoding=json"
    while True:
        try:
            async with websockets.connect(uri) as ws:
                hello = json.loads(await ws.recv())
                heartbeat_interval = hello["d"]["heartbeat_interval"] / 1000.0

                await ws.send(json.dumps({
                    "op": 2,
                    "d": {
                        "token": TOKEN,
                        "intents": 0,
                        "properties": {
                            "os": "linux",
                            "browser": "previx",
                            "device": "previx",
                        },
                        "presence": {
                            "status": "online",
                            "activities": [{
                                "name": "Up and Running",
                                "type": 3,
                            }],
                        },
                    },
                }))

                await asyncio.sleep(3)

                await ws.send(json.dumps({
                    "op": 4,
                    "d": {
                        "guild_id": GUILD_ID,
                        "channel_id": VOICE_CHANNEL_ID,
                        "self_mute": False,
                        "self_deaf": True,
                    },
                }))

                print("[MODUL 3: VOICE AFK] Terhubung & masuk voice channel.")

                while True:
                    await asyncio.sleep(heartbeat_interval)
                    await ws.send(json.dumps({"op": 1, "d": None}))

        except Exception as e:
            print(f"[MODUL 3 ERROR] Koneksi putus ({e}), nyambung ulang dalam 5 detik...")
            await asyncio.sleep(5)
