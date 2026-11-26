skills = {
    "Fireball": {"damage": 50, "cost": 20, "description": "Bola api yang membakar lawan."},
    "Thunder Strike": {"damage": 80, "cost": 35, "description": "Petir dengan damage besar."},
    "Ultimate Slash": {"damage": 120, "cost": 50, "description": "Tebasan pamungkas."},
}

# Senjata yang dijual Blacksmith (price 0 = senjata awal).
weapons = {
    "Wooden Sword": {"damage": 10, "price": 0, "description": "Pedang latihan dari kayu."},
    "Short Sword": {"damage": 18, "price": 70, "description": "Ringan dan murah, cocok untuk pemula."},
    "Iron Sword": {"damage": 25, "price": 120, "description": "Pedang besi standar para petualang."},
    "Steel Sword": {"damage": 38, "price": 240, "description": "Baja tempaan, tajam dan seimbang."},
    "Giantbane": {"damage": 52, "price": 380, "description": "Pedang besar untuk menumbangkan makhluk raksasa."},
}

potions = {
    "Health Potion": {"heal": 50, "cost": 30, "description": "Memulihkan 50 HP."},
    "Greater Health Potion": {"heal": 100, "cost": 60, "description": "Memulihkan 100 HP."},
    "Mana Potion": {"restore": 40, "cost": 40, "description": "Memulihkan 40 SP."},
}

# Label trait yang ditampilkan ke pemain saat battle dimulai.
TRAIT_LABELS = {
    "crit": "Serangan kritikal",
    "dodge": "Lincah (bisa menghindar)",
    "double": "Menyerang dua kali",
    "pierce": "Menembus defense",
    "lifesteal": "Menyerap darah",
    "steal": "Mencuri gold",
    "poison": "Meracuni/melukai",
    "charge": "Serangan berat (bersiap dulu)",
    "regen": "Beregenerasi",
    "enrage": "Mengamuk saat terluka",
}

# Tier 1: awal perjalanan | Tier 2: menengah | Tier 3: berbahaya.
# Trait: crit/dodge/double/steal = peluang, pierce = True, lifesteal = rasio,
# poison = {chance, dmg, turns, label}, charge = tiap N giliran, regen = HP/giliran,
# enrage = ambang rasio HP.
enemies = [
    # ---- Tier 1 ----
    {"name": "Slime", "tier": 1, "hp": 60, "damage": 12, "gold": 15, "exp": 20, "defense": 0,
     "traits": {}},
    {"name": "Goblin", "tier": 1, "hp": 80, "damage": 16, "gold": 25, "exp": 30, "defense": 2,
     "traits": {"crit": 0.15}},
    {"name": "Forest Wolf", "tier": 1, "hp": 75, "damage": 15, "gold": 25, "exp": 30, "defense": 1,
     "traits": {"double": 0.25}},
    {"name": "Cave Bat", "tier": 1, "hp": 50, "damage": 13, "gold": 20, "exp": 28, "defense": 0,
     "traits": {"dodge": 0.30, "lifesteal": 0.5}},
    # ---- Tier 2 ----
    {"name": "Bandit Scout", "tier": 2, "hp": 115, "damage": 22, "gold": 50, "exp": 50, "defense": 4,
     "traits": {"steal": 0.35}},
    {"name": "Giant Spider", "tier": 2, "hp": 105, "damage": 20, "gold": 45, "exp": 50, "defense": 3,
     "traits": {"poison": {"chance": 0.40, "dmg": 7, "turns": 3, "label": "Racun"}}},
    {"name": "Skeleton Knight", "tier": 2, "hp": 140, "damage": 24, "gold": 50, "exp": 55, "defense": 8,
     "traits": {}},
    {"name": "Orc Brute", "tier": 2, "hp": 165, "damage": 24, "gold": 60, "exp": 60, "defense": 4,
     "traits": {"charge": 3}},
    {"name": "Goblin Shaman", "tier": 2, "hp": 95, "damage": 26, "gold": 55, "exp": 55, "defense": 2,
     "traits": {"pierce": True}},
    # ---- Tier 3 ----
    {"name": "Dark Mage", "tier": 3, "hp": 125, "damage": 31, "gold": 75, "exp": 75, "defense": 3,
     "traits": {"pierce": True, "crit": 0.15}},
    {"name": "Werewolf", "tier": 3, "hp": 155, "damage": 27, "gold": 80, "exp": 80, "defense": 5,
     "traits": {"double": 0.30, "lifesteal": 0.3}},
    {"name": "Forest Troll", "tier": 3, "hp": 195, "damage": 27, "gold": 85, "exp": 85, "defense": 6,
     "traits": {"regen": 8}},
    {"name": "Stone Golem", "tier": 3, "hp": 210, "damage": 27, "gold": 90, "exp": 90, "defense": 12,
     "traits": {"charge": 3}},
    {"name": "Wraith", "tier": 3, "hp": 130, "damage": 29, "gold": 80, "exp": 85, "defense": 2,
     "traits": {"dodge": 0.30, "pierce": True}},
]

# Boss terakhir: dipilih acak tiap petualangan.
bosses = [
    {
        "name": "Direwolf",
        "tier": 4,
        "hp": 365,
        "damage": 26,
        "gold": 250,
        "exp": 300,
        "defense": 6,
        "traits": {
            "double": 0.30,
            "crit": 0.12,
            "poison": {"chance": 0.22, "dmg": 7, "turns": 3, "label": "Luka cakar"},
            "enrage": 0.40,
        },
        "intro": "Lolongan panjang bergema. Seekor Direwolf raksasa melompat dari balik kabut!",
        "camp_hint": "Dari kejauhan terdengar lolongan serigala yang membuat bulu kudukmu berdiri.",
    },
    {
        "name": "Giant",
        "tier": 4,
        "hp": 465,
        "damage": 28,
        "gold": 250,
        "exp": 300,
        "defense": 8,
        "traits": {
            "charge": 3,
            "enrage": 0.35,
        },
        "intro": "Tanah bergetar. Seorang Giant setinggi pohon tua menunduk dan menatapmu!",
        "camp_hint": "Tanah bergetar pelan setiap beberapa detik, seperti langkah sesuatu yang sangat besar.",
    },
]

# Pengali damage saat serangan berat (charge) dilepaskan.
CHARGE_MULTIPLIER = 2.0
ENRAGE_MULTIPLIER = 1.3

levels = (
    {"name": "Novice", "exp": 0},
    {"name": "Warrior", "exp": 100},
    {"name": "Elite", "exp": 250},
    {"name": "Legend", "exp": 500},
    {"name": "Mythic", "exp": 850},
)

# Misi Papan Desa. target "*" = monster apa saja.
quests = [
    {"id": "goblin_hunt", "title": "Teror Goblin", "target": "Goblin", "need": 3,
     "gold": 90, "exp": 50, "item": ("Health Potion", 1),
     "description": "Goblin menjarah ladang warga. Bunuh 3 Goblin."},
    {"id": "slime_cleanup", "title": "Sumur Berlendir", "target": "Slime", "need": 4,
     "gold": 60, "exp": 40, "item": None,
     "description": "Slime mengotori sumur desa. Bunuh 4 Slime."},
    {"id": "wolf_pack", "title": "Kawanan Serigala", "target": "Forest Wolf", "need": 3,
     "gold": 100, "exp": 60, "item": ("Mana Potion", 1),
     "description": "Ternak warga diterkam serigala. Bunuh 3 Forest Wolf."},
    {"id": "bat_cave", "title": "Gua Kelelawar", "target": "Cave Bat", "need": 3,
     "gold": 80, "exp": 50, "item": None,
     "description": "Kelelawar mengganggu para penebang. Bunuh 3 Cave Bat."},
    {"id": "bandit_bounty", "title": "Buronan Bandit", "target": "Bandit Scout", "need": 2,
     "gold": 140, "exp": 80, "item": None,
     "description": "Pengintai bandit mengawasi jalan. Bunuh 2 Bandit Scout."},
    {"id": "spider_nest", "title": "Sarang Laba-laba", "target": "Giant Spider", "need": 2,
     "gold": 140, "exp": 80, "item": ("Health Potion", 2),
     "description": "Sarang raksasa di hutan timur. Bunuh 2 Giant Spider."},
    {"id": "bone_breaker", "title": "Pemecah Tulang", "target": "Skeleton Knight", "need": 2,
     "gold": 160, "exp": 100, "item": ("Greater Health Potion", 1),
     "description": "Ksatria tulang bangkit dari reruntuhan. Bunuh 2 Skeleton Knight."},
    {"id": "orc_trouble", "title": "Masalah Orc", "target": "Orc Brute", "need": 2,
     "gold": 180, "exp": 110, "item": None,
     "description": "Orc Brute memblokir jalan dagang. Bunuh 2 Orc Brute."},
    {"id": "forest_purge", "title": "Pembersihan Hutan", "target": "*", "need": 6,
     "gold": 150, "exp": 90, "item": ("Greater Health Potion", 1),
     "description": "Kepala desa ingin hutan lebih aman. Bunuh 6 monster apa saja."},
]
quests_by_id = {quest["id"]: quest for quest in quests}
