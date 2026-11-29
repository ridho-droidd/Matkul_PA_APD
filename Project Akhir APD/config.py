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

# Jumlah titik perjalanan sebelum camp & boss terakhir.
ADVENTURE_STAGES = 10

# Stage ini selalu berisi event Camp (satu-satunya kesempatan pulang ke desa).
CAMP_STAGE = 5

# Peluang tipe encounter. Total bobot tidak harus 100.
ENCOUNTER_WEIGHTS = {
    "battle": 60,
    "event": 40,
}

# Bobot tier musuh per stage(biar gak ez musuhnya): {stage: {tier: bobot}}.
STAGE_TIER_WEIGHTS = {
    1: {1: 100},
    2: {1: 75, 2: 25},
    3: {1: 35, 2: 65},
    4: {2: 75, 3: 25},
    5: {2: 45, 3: 55},
    6: {2: 40, 3: 60},
    7: {2: 25, 3: 75},
    8: {2: 15, 3: 85},
    9: {3: 100},
    10: {3: 100},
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
