GAME_TITLE = "An Average Adventure"
GAME_VERSION = "0.3"

STARTING_HP = 200
STARTING_SP = 100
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
ADVENTURE_STAGES = 6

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
    6: {2: 25, 3: 75},
}

# Peluang musuh menjatuhkan Health Potion setelah dikalahkan.
POTION_DROP_CHANCE = 0.5

# Defend: kurangi damage yang diterima & pulihkan sedikit SP.
DEFEND_REDUCTION = 0.4
DEFEND_SP_GAIN = 10

# Desa
INN_PRICE = 30
MAX_ACTIVE_QUESTS = 3
# Peluang tiap battle diarahkan ke monster yang diperlukan misi aktif.
QUEST_TARGET_CHANCE = 0.70

# Camp sebelum boss (fixed event dah pasti ketemu): Full Heal.
CAMP_HEAL_RATIO = 1.0
