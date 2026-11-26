skills = {
    "Fireball": {"damage": 50, "cost": 20, "description": "Bola api yang membakar lawan."},
    "Thunder Strike": {"damage": 80, "cost": 35, "description": "Petir dengan damage besar."},
    "Ultimate Slash": {"damage": 120, "cost": 50, "description": "Tebasan pamungkas."},
}

weapons = {
    "Wooden Sword": {"damage": 10, "price": 0},
    "Iron Sword": {"damage": 25, "price": 120},
    "Dragon Slayer": {"damage": 50, "price": 350},
}

potions = {
    "Health Potion": {"heal": 50, "cost": 30, "description": "Memulihkan 50 HP."},
    "Greater Health Potion": {"heal": 100, "cost": 60, "description": "Memulihkan 100 HP."},
    "Mana Potion": {"restore": 40, "cost": 40, "description": "Memulihkan 40 SP."},
}

enemies = [
    {"name": "Slime", "hp": 100, "damage": 15, "gold": 20, "exp": 25, "defense": 0},
    {"name": "Goblin", "hp": 150, "damage": 25, "gold": 35, "exp": 40, "defense": 3},
    {"name": "Skeleton Knight", "hp": 200, "damage": 35, "gold": 50, "exp": 60, "defense": 8},
    {"name": "Forest Wolf", "hp": 125, "damage": 30, "gold": 30, "exp": 35, "defense": 2},
    {"name": "Bandit Scout", "hp": 175, "damage": 28, "gold": 55, "exp": 50, "defense": 4},
]

boss = {
    "name": "Ancient Dragon",
    "hp": 500,
    "damage": 50,
    "gold": 200,
    "exp": 250,
    "defense": 12,
}

levels = (
    {"name": "Novice", "exp": 0},
    {"name": "Warrior", "exp": 100},
    {"name": "Elite", "exp": 250},
    {"name": "Legend", "exp": 500},
    {"name": "Mythic", "exp": 850},
)
