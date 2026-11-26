# An Average Adventure  (v0.3)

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

## Alur permainan (v0.3)

1. **Mulai dari Desa Ashbrook** — hub dengan:
   - **Toko Potion**: Health / Greater Health / Mana Potion.
   - **Blacksmith**: Short Sword, Iron Sword, Steel Sword, Giantbane.
   - **Papan Misi**: misi berburu (kayak *bunuh 3 Goblin*), max 3 misi, hadiah Gold/EXP/item.
   - **Penginapan**: pulihkan HP & SP penuh (30 Gold).
2. **Ekspedisi ke Hutan Terlupakan** — 6 stage berisi battle/event acak. Di fase *Preparation*
   kamu boleh **Kembali ke Desa** tanpa kehilangan nyawa (progres stage tersimpan).
3. **Camp Terakhir** — event tetap sebelum boss: HP & SP pulih penuh otomatis.
4. **Boss akhir** — dipilih acak tiap petualangan: **Direwolf** atau **Giant**.

### Sistem nyawa
Kamu punya **2 nyawa**. Jika kalah pertama kali, seseorang menemukanmu pingsan di tengah hutan
dan membawamu kembali ke desa (HP 60%, SP 50%, ekspedisi diulang dari awal). Jika kalah lagi, kamu mati
dan game over.

### Monster
14 monster biasa dalam 3 tier (muncul sesuai stage) dengan sifat berbeda:
kritikal, menghindar, serangan ganda, menembus defense, menyerap darah, mencuri gold,
racun, serangan berat (bersiap dulu → gunakan **Defend**!), regenerasi, dan mengamuk.
Monster target misi aktif lebih sering muncul.

### Boss
- **Direwolf** — cepat: serangan double, ngecrit, efek bleeding, mengamuk di bawah 40% HP.
- **Giant** — lambat tapi sakit: tiap 3 giliran serang dengan damage 2x (Defend saat bersiap!), mengamuk di bawah 35% HP.

### Aksi battle
Attack • Skill • **Defend** (damage diterima -40%, +10 SP) • Open Inventory • Check Status • Give Up

## Struktur

- `main.py`: menu utama, ekspedisi, camp, sistem nyawa.
- `village.py`: desa, toko potion, blacksmith, penginapan.
- `quests.py`: papan misi dan pelacakan progres.
- `battle.py`: pertarungan, sifat monster, pemilihan musuh per stage, preparation phase.
- `events.py`: random event (termasuk Ambush).
- `player.py`: pembuatan, status, level, dan sistem nyawa.
- `inventori.py`: potion, weapon, dan item.
- `leaderboard.py`: ranking permanen dalam JSON.
- `data.py`: skill, weapon, potion, monster, boss, dan daftar misi.
- `ui.py`: helper Rich dan InquirerPy.
- `config.py`: pengaturan permainan (stage, nyawa, harga, bobot tier, dll).
- `data/leaderboard.json`: hasil petualangan.

## Random events

1. Roadside Shrine — pilih memulihkan HP atau SP.
2. Abandoned Chest — peti berisi gold/item atau jebakan.
3. Wandering Merchant — membeli potion atau Iron Sword.
4. Lost Traveller — membantu pengelana untuk peluang mendapat potion.
5. Hidden Trap — menjinakkan jebakan atau mencari jalan memutar.
6. Quiet Camp — beristirahat atau mencari barang.
7. Ambush! — diserang monster mendadak.
