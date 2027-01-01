import asyncio
from modules.scholarship import start_scholarship_module
from modules.exchange import start_exchange_module
from modules.presence import start_presence_module


async def main():
    print("Memulai sistem modular Previx Radar...")
    await asyncio.gather(
        start_presence_module(),     # Modul 3: Voice AFK & Presence
        start_scholarship_module(),  # Modul 1: Beasiswa S1
        start_exchange_module(),     # Modul 2: Pertukaran Pelajar & Camp
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSistem dimatikan.")
