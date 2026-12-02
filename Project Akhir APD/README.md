# An Average Adventure

Game RPG teks yang dimainkan di terminal. Dibuat pakai Python untuk Endfield Group Project (versi 0.3).

Library yang dipakai:
- rich, untuk tampilan panel dan tabel di terminal
- InquirerPy, untuk menu yang dipilih pakai tombol panah

Data leaderboard disimpan di file JSON.

## Cara menjalankan

Buat virtual environment dulu:

```
python -m venv .venv
```

Aktifkan, lalu install library dan jalankan game:

```
pip install -r requirements.txt
python main.py
```

Gunakan terminal biasa (CMD, PowerShell, atau terminal Linux/Mac). Menu panah kadang tidak jalan di terminal bawaan editor.

## Cara bermain

1. Masukkan nama, lalu pilih class (Warrior, Ranger, atau Mage).
2. Kamu mulai di Desa Ashbrook. Di desa ada toko potion, blacksmith, papan misi, dan penginapan.
3. Kalau sudah siap, masuk ke hutan. Ada 12 stage (bisa diubah di menu Pengaturan, 1-12). Di tiap stage kamu ketemu monster atau event acak.
4. Setelah tiap stage ada fase Preparation. Di sini kamu pulih sedikit dan bisa cek inventory atau status.
5. Stage 7 selalu berisi Camp. HP dan SP kamu pulih 25%. Ini satu-satunya tempat untuk kembali ke desa. Kalau pulang lewat Camp, ekspedisi berikutnya dimulai lagi dari Stage 1.
6. Setelah stage terakhir ada Camp terakhir sebelum boss. HP dan SP pulih 50%. Dari sini tidak bisa pulang.
7. Terakhir kamu lawan boss. Bossnya Direwolf atau Giant, dipilih acak tiap main.

Setelah mengalahkan monster, tekan Enter untuk lanjut.

### Nyawa

Kamu punya 2 nyawa. Kalau kalah pertama kali, ada orang yang menemukanmu pingsan di hutan dan membawamu pulang ke desa. HP kamu 60% dan SP 50%, lalu ekspedisi harus diulang dari stage 1. Kalau kalah lagi, kamu mati dan game selesai.

### Desa

- Toko Potion: beli Health Potion, Greater Health Potion, dan Mana Potion. Jumlah yang dibeli diketik sendiri (harus angka, tidak boleh kosong, maksimal sesuai Gold; 0 untuk batal). Pedagang keliling juga begitu.
- Blacksmith: beli Short Weapon, Iron Weapon, Steel Weapon, dan Giantbane.
- Papan Misi: ambil misi seperti "bunuh 3 Goblin". Maksimal 3 misi sekaligus. Hadiahnya gold, EXP, dan kadang potion. Monster yang dibutuhkan misi lebih sering muncul.
- Penginapan: pulihkan HP dan SP sampai penuh, harganya 30 gold.

## Class

| Class | HP | SP | ATK | Crit | Dodge |
|---|---|---|---|---|---|
| Warrior | 260 | 100 | +8 | 8% | 0% |
| Ranger | 200 | 100 | +2 | 30% | 15% |
| Mage | 150 | 200 | +0 | 10% | 5% |

Warrior punya HP dan ATK paling tinggi. Ranger punya crit dan dodge paling tinggi. Mage punya HP paling kecil (150), tapi SP-nya besar.

### Skill

Skill ke-3 tiap class baru terbuka di level 4.

| Class | Skill | Damage | SP | Level |
|---|---|---|---|---|
| Warrior | Double Slash | 30 x 2 | 20 | 1 |
| Warrior | Headsplitter | 95 | 50 | 1 |
| Warrior | Carnage | 20 x 7 | 90 | 4 |
| Ranger | Volley Shot | 40 | 10 | 1 |
| Ranger | Giant Hunter | 70 | 30 | 1 |
| Ranger | Chronos Rose | 180 (pasti crit) | 70 | 4 |
| Mage | Magic Missiles | 20 x 3 | 15 | 1 |
| Mage | Lightning Strike | 100 | 60 | 1 |
| Mage | Phoenix Bloom | 200 | 100 | 4 |

Catatan soal skill:
- Untuk skill yang hitnya lebih dari satu, tiap hit hanya kena setengah DEF musuh.
- Damage Chronos Rose sudah termasuk crit.
- Skill yang masih terkunci tetap muncul di menu, tapi tidak bisa dipakai.

### Level

Level naik dari EXP. Tiap naik level, HP naik 15, SP naik 8, dan ATK naik 3.

| Level | Nama | EXP |
|---|---|---|
| 1 | Novice | 0 |
| 2 | Adept | 60 |
| 3 | Elite | 150 |
| 4 | Legend | 250 |
| 5 | Mythic | 400 |

## Pertarungan

Pilihan di giliranmu:
- Attack: serangan biasa.
- Skill: pakai skill class kamu (butuh SP).
- Defend: damage yang masuk berkurang 40% dan SP bertambah 10.
- Open Inventory: pakai potion.
- Check Status: lihat status (tidak memakai giliran).
- Give Up: tidak bisa kabur, musuh tetap menyerang.

Layar dibersihkan tiap giliran. Yang tampil hanya info musuh, log giliran sebelumnya, dan status kamu sekarang.

## Monster

Ada 14 monster biasa dalam 3 tingkat. Makin jauh stage-nya, makin kuat monster yang muncul. Sebagian monster punya sifat khusus:
- kritikal
- bisa menghindar
- menyerang dua kali
- menembus defense
- menyerap darah
- mencuri gold
- meracuni
- serangan berat (bersiap dulu satu giliran, jadi pakai Defend)
- beregenerasi

Kalau monster bersiap untuk serangan berat, ada tulisan peringatannya di layar.

## Boss

- Direwolf (HP 375, ATK 27): menyerang dua kali, bisa crit, bisa bikin luka cakar, dan mengamuk saat HP di bawah 40%.
- Giant (HP 465, ATK 28): tiap 3 giliran dia bersiap lalu menghantam dengan damage 2 kali lipat. Mengamuk saat HP di bawah 35%.

## Pengaturan (untuk testing)

Menu utama punya opsi **Pengaturan**. Isinya:
- Jumlah Stage: 1 sampai 12. Tier musuh ikut menyesuaikan supaya kesulitannya tetap naik bertahap.
- Level Awal: karakter baru langsung mulai di level 1 sampai 5 (stat naik seperti level up biasa).
- Stat Class: ubah HP, SP, ATK, Crit, dan Dodge tiap class. Ada tombol reset per class dan reset semua.

Pengaturan disimpan di `data/settings.json`. Camp di Stage 7 hanya muncul kalau jumlah stage minimal 7. Run dengan pengaturan non-default ditandai `(custom)` di leaderboard.

## Event acak

Ada 6 event acak di perjalanan:
1. Roadside Shrine: pulihkan HP atau SP.
2. Abandoned Chest: isinya gold atau item, tapi bisa juga jebakan.
3. Wandering Merchant: beli potion atau Iron Weapon.
4. Lost Traveller: bantu pengelana, siapa tahu dapat potion.
5. Hidden Trap: jinakkan jebakan atau cari jalan lain.
6. Ambush: tiba-tiba diserang monster.

## Mode input

Saat game dimulai kamu memilih cara input (bisa diganti lagi di Pengaturan > Mode Input):
- **Arrow**: tombol panah atas/bawah lalu Enter (memakai InquirerPy).
- **Ketik**: menu berbentuk daftar bernomor, ketik nomornya lalu Enter. Mode ini memakai `input()` dan `print()` bawaan Python. Input kosong, huruf, atau nomor di luar daftar ditolak dan diminta ulang.

Kalau InquirerPy tidak terpasang, game otomatis memakai mode ketik. Library `rich` tetap dibutuhkan.

## Leaderboard

Menu utama > Lihat Leaderboard:
- Lihat Leaderboard: pilih urut berdasarkan Skor atau Kill (terbesar di atas).
- Ubah Nama Entri: ganti nama satu entri (nama baru divalidasi seperti saat membuat karakter).
- Cari Pemain: cari berdasarkan nama (tidak peduli huruf besar/kecil, cukup sebagian nama). Kolom pencarian tidak boleh kosong.
- Hapus Data: hapus satu entri atau semua entri (ada konfirmasi dulu).

## Konsep Python yang dipakai (untuk laporan)

| Konsep | Dipakai di |
|---|---|
| List | `player["inventory"]`, `player["weapons"]`, data leaderboard (`load_data`) |
| Tuple | `levels` di `data.py`, `OPSI_URUT` di `leaderboard.py`, hasil `cari_nama` (peringkat, entri) |
| Dictionary | `classes`, `class_skills`, `enemies`, data `player`, entri leaderboard |
| Set | `adventure_report` di `main.py`: `set(player["defeated"])`; `JAWABAN_YA` dan `JAWABAN_TIDAK` di `ui.py` |
| Struktur bertingkat | `player["quests"]["active"]` (dictionary berisi list berisi dictionary) |
| Searching | `cari_nama` di `leaderboard.py` (linear search) |
| Sorting | `urutkan_data` di `leaderboard.py` (urut skor atau kill) |
| Ubah data | `ubah_nama` di `leaderboard.py` |
| Hapus data | `hapus_entri` dan `hapus_semua` di `leaderboard.py` |
| `input()` dan `print()` | mode ketik di `ui.py`: `_pilih_ketik`, `input_teks`, `konfirmasi`, `GameConsole.cetak`, `pilih_mode_input` |
| Error handling | `validasi_nama` (`player.py`), `input_jumlah` (`ui.py`), baca/simpan JSON (`leaderboard.py`) |

## Isi folder

- `main.py`: menu utama, alur ekspedisi, camp, dan sistem nyawa
- `village.py`: desa, toko potion, blacksmith, penginapan
- `quests.py`: papan misi
- `battle.py`: pertarungan, skill, dan fase Preparation
- `events.py`: event acak dan Camp stage 7
- `player.py`: buat karakter, pilih class, level, status
- `inventori.py`: potion dan senjata
- `leaderboard.py`: ranking di JSON (urut, cari, hapus)
- `data.py`: data class, skill, senjata, potion, monster, boss, level, dan misi
- `ui.py`: fungsi tampilan dan menu
- `settings.py`: menu Pengaturan (jumlah stage, level awal, stat class)
- `config.py`: pengaturan game (jumlah stage, nyawa, harga, dan lain-lain)
- `data/leaderboard.json`: hasil petualangan
- `data/settings.json`: pengaturan (dibuat otomatis)

Kalau mau mengubah balance, kebanyakan angkanya ada di `data.py` dan `config.py`.
