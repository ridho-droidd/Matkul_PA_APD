GAME_TITLE = "An Average Adventure"
GAME_VERSION = "0.3"

# HP dan SP awal diatur per class di data.py.
STARTING_GOLD = 100
STARTING_DEF = 0

# Damage dasar serangan biasa (ditambah damage senjata + bonus ATK dari level).
BASE_ATTACK = 20
ATK_PER_LEVEL = 3
PLAYER_CRIT_CHANCE = 0.10
PLAYER_CRIT_MULT = 1.5

# Nyawa: kalah pertama = diselamatkan warga & kembali ke desa, kalah kedua = mati lol.
MAX_LIVES = 2
RESPAWN_HP_RATIO = 0.6
RESPAWN_SP_RATIO = 0.5

# Jumlah titik perjalanan sebelum camp & boss terakhir (default, bisa diubah di menu Pengaturan).
ADVENTURE_STAGES = 12
MIN_STAGES = 1
MAX_STAGES = 12

# Stage ini selalu berisi event Camp (satu-satunya kesempatan pulang ke desa).
# Kalau jumlah stage lebih kecil dari angka ini, Camp tengah jalan tidak muncul.
# Camp terakhir (sebelum boss) selalu ada dan tidak bisa pulang.
CAMP_STAGE = 7

# Peluang tipe encounter. Total bobot tidak harus 100.
ENCOUNTER_WEIGHTS = {
    "battle": 60,
    "event": 40,
}

# Bobot tier musuh per stage(biar gak ez musuhnya): {stage: {tier: bobot}}.
# Tabel ini dibuat untuk 12 stage. Kalau jumlah stage diubah di Pengaturan,
# stage dipetakan secara proporsional (lihat settings.tier_weights_for).
STAGE_TIER_WEIGHTS = {
    1: {1: 100},
    2: {1: 80, 2: 20},
    3: {1: 50, 2: 50},
    4: {1: 25, 2: 75},
    5: {2: 75, 3: 25},
    6: {2: 55, 3: 45},
    7: {2: 45, 3: 55},
    8: {2: 35, 3: 65},
    9: {2: 25, 3: 75},
    10: {2: 15, 3: 85},
    11: {2: 10, 3: 90},
    12: {3: 100},
}

# Peluang musuh menjatuhkan Health Potion setelah dikalahkan.
POTION_DROP_CHANCE = 0.5

# Skill multi-hit (mis. 20x7): tiap hit hanya terkena sebagian DEF musuh.
MULTIHIT_DEFENSE_FACTOR = 0.5

# Defend: kurangi damage yang diterima & pulihkan sedikit SP.
DEFEND_REDUCTION = 0.4
DEFEND_SP_GAIN = 10

# Desa
INN_PRICE = 30
MAX_ACTIVE_QUESTS = 3
# Peluang tiap battle diarahkan ke monster yang diperlukan misi aktif.
QUEST_TARGET_CHANCE = 0.70

# Camp sebelum boss (fixed event dah pasti ketemu): heal 50% dari HP & SP maksimum.
CAMP_HEAL_RATIO = 0.5

# Camp di CAMP_STAGE: heal 25% dari HP & SP maksimum, dan bisa pulang ke desa.
MID_CAMP_HEAL_RATIO = 0.25
