# Chronicles of the Forgotten

Text-based RPG berbasis Python dengan:
- Rich untuk panel, tabel, dan tampilan terminal.
- InquirerPy untuk menu interaktif dengan tombol panah.
- Modular Python untuk memisahkan sistem.
- JSON untuk menyimpan leaderboard secara permanen.

## Instalasi

```bash
python -m venv .venv
```

Aktifkan virtual environment, lalu:

```bash
pip install -r requirements.txt
python main.py
```

## Struktur

- `main.py`: menu utama dan alur petualangan.
- `battle.py`: pertarungan dan preparation phase.
- `events.py`: random event non-combat.
- `player.py`: pembuatan dan status karakter.
- `inventori.py`: potion, weapon, dan item.
- `leaderboard.py`: ranking permanen dalam JSON.
- `data.py`: data skill, weapon, potion, enemy, boss.
- `ui.py`: helper Rich dan InquirerPy.
- `config.py`: pengaturan permainan.
- `data/leaderboard.json`: hasil petualangan.

## Random events saat ini

1. Roadside Shrine — pilih memulihkan HP atau SP.
2. Abandoned Chest — peti berisi gold/item atau jebakan.
3. Wandering Merchant — membeli potion atau Iron Sword.
4. Lost Traveller — membantu pengelana untuk peluang mendapat potion.
5. Hidden Trap — menjinakkan jebakan atau mencari jalan memutar.
6. Quiet Camp — beristirahat atau mencari barang.
