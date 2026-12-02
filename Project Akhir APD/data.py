# Class yang bisa dipilih di awal game.
# crit/dodge = peluang (0.25 = 25%). atk = bonus damage serangan biasa.
classes = {
    "Warrior": {
        "hp": 260, "sp": 100, "atk": 8, "crit": 0.08, "dodge": 0.00,
        "tagline": "HP dan ATK tinggi",
        "description": "Petarung garis depan. Tahan banting dan pukulannya berat.",
    },
    "Ranger": {
        "hp": 200, "sp": 100, "atk": 2, "crit": 0.30, "dodge": 0.15,
        "tagline": "Crit dan dodge tinggi",
        "description": "Lincah dan sering mengenai titik lemah musuh.",
    },
    "Mage": {
        "hp": 150, "sp": 200, "atk": 0, "crit": 0.10, "dodge": 0.05,
        "tagline": "SP besar, HP agak rendah",
        "description": "Rapuh, tapi punya cadangan SP untuk banyak skill.",
    },
}

# Skill per class.
# damage = damage per hit, hits = jumlah hit (total = damage x hits),
# unlock = level minimal, crit = True berarti selalu kritikal (damage sudah termasuk crit).
class_skills = {
    "Warrior": {
        "Double Slash": {"damage": 30, "hits": 2, "cost": 20, "unlock": 1},
        "Headsplitter": {"damage": 95, "hits": 1, "cost": 50, "unlock": 1},
        "Carnage": {"damage": 20, "hits": 7, "cost": 90, "unlock": 4},
    },
    "Ranger": {
        "Volley Shot": {"damage": 40, "hits": 1, "cost": 10, "unlock": 1},
        "Giant Hunter": {"damage": 70, "hits": 1, "cost": 30, "unlock": 1},
        "Chronos Rose": {"damage": 180, "hits": 1, "cost": 70, "unlock": 4, "crit": True},
    },
    "Mage": {
        "Magic Missiles": {"damage": 20, "hits": 3, "cost": 15, "unlock": 1},
        "Lightning Strike": {"damage": 100, "hits": 1, "cost": 60, "unlock": 1},
        "Phoenix Bloom": {"damage": 200, "hits": 1, "cost": 100, "unlock": 4},
    },
}

# Senjata yang dijual Blacksmith (price 0 = senjata awal).
weapons = {
    "Wooden Weapon": {"damage": 10, "price": 0, "description": "Senjata latihan dari kayu."},
    "Short Weapon": {"damage": 18, "price": 70, "description": "Ringan dan murah, cocok untuk pemula."},
    "Iron Weapon": {"damage": 25, "price": 120, "description": "Senjata besi standar para petualang."},
    "Steel Weapon": {"damage": 38, "price": 240, "description": "Baja tempaan, tajam dan seimbang."},
    "Giantbane": {"damage": 52, "price": 380, "description": "Senjata besar untuk menumbangkan makhluk raksasa."},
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
    {"name": "Slime", "tier": 1, "hp": 90, "damage": 17, "gold": 15, "exp": 20, "defense": 0,
     "traits": {}},
    {"name": "Goblin", "tier": 1, "hp": 125, "damage": 23, "gold": 25, "exp": 30, "defense": 2,
     "traits": {"crit": 0.15}},
    {"name": "Forest Wolf", "tier": 1, "hp": 110, "damage": 21, "gold": 25, "exp": 30, "defense": 1,
     "traits": {"double": 0.25}},
    {"name": "Cave Bat", "tier": 1, "hp": 75, "damage": 18, "gold": 20, "exp": 28, "defense": 0,
     "traits": {"dodge": 0.30, "lifesteal": 0.5}},
    # ---- Tier 2 ----
    {"name": "Bandit Scout", "tier": 2, "hp": 175, "damage": 31, "gold": 50, "exp": 50, "defense": 4,
     "traits": {"steal": 0.35}},
    {"name": "Giant Spider", "tier": 2, "hp": 160, "damage": 29, "gold": 45, "exp": 50, "defense": 3,
     "traits": {"poison": {"chance": 0.40, "dmg": 7, "turns": 3, "label": "Racun"}}},
    {"name": "Skeleton Knight", "tier": 2, "hp": 215, "damage": 34, "gold": 50, "exp": 55, "defense": 8,
     "traits": {}},
    {"name": "Orc Brute", "tier": 2, "hp": 250, "damage": 34, "gold": 60, "exp": 60, "defense": 4,
     "traits": {"charge": 3}},
    {"name": "Goblin Shaman", "tier": 2, "hp": 145, "damage": 38, "gold": 55, "exp": 55, "defense": 2,
     "traits": {"pierce": True}},
    # ---- Tier 3 ----
    {"name": "Dark Mage", "tier": 3, "hp": 195, "damage": 44, "gold": 75, "exp": 75, "defense": 3,
     "traits": {"pierce": True, "crit": 0.15}},
    {"name": "Werewolf", "tier": 3, "hp": 240, "damage": 39, "gold": 80, "exp": 80, "defense": 5,
     "traits": {"double": 0.30, "lifesteal": 0.3}},
    {"name": "Forest Troll", "tier": 3, "hp": 300, "damage": 39, "gold": 85, "exp": 85, "defense": 6,
     "traits": {"regen": 8}},
    {"name": "Stone Golem", "tier": 3, "hp": 320, "damage": 39, "gold": 90, "exp": 90, "defense": 12,
     "traits": {"charge": 3}},
    {"name": "Wraith", "tier": 3, "hp": 205, "damage": 42, "gold": 80, "exp": 85, "defense": 2,
     "traits": {"dodge": 0.30, "pierce": True}},
]

# Boss terakhir: dipilih acak tiap petualangan.
bosses = [
    {
        "name": "Direwolf",
        "tier": 4,
        "hp": 375,
        "damage": 27,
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
    {"name": "Adept", "exp": 60},
    {"name": "Elite", "exp": 150},
    {"name": "Legend", "exp": 250},
    {"name": "Mythic", "exp": 400},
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
