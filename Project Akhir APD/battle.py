import random
from copy import deepcopy
from config import (
    BASE_ATTACK, PLAYER_CRIT_CHANCE, PLAYER_CRIT_MULT, STAGE_TIER_WEIGHTS,
    POTION_DROP_CHANCE, DEFEND_REDUCTION, DEFEND_SP_GAIN, QUEST_TARGET_CHANCE,
)
from data import (
    skills, weapons, enemies, quests_by_id, TRAIT_LABELS, CHARGE_MULTIPLIER, ENRAGE_MULTIPLIER,
)
from inventori import use_potion, add_item
from player import show_status, add_exp
from quests import update_quests
from ui import pilih_menu, console, tampilkan_panel, tampilkan_status_ringkas, konfirmasi


def _quest_targets(player, max_tier):
    """Musuh target misi aktif (belum selesai) yang tier-nya masih masuk akal di stage ini."""
    wanted = []
    for entry in player["quests"]["active"]:
        quest = quests_by_id[entry["id"]]
        if entry["progress"] >= quest["need"] or quest["target"] == "*":
            continue
        for enemy in enemies:
            if enemy["name"] == quest["target"] and enemy["tier"] <= max_tier:
                wanted.append(enemy)
    return wanted


def pick_enemy(stage, player=None):
    """Pilih musuh acak sesuai tier stage. Monster target misi aktif lebih sering muncul."""
    stage = max(min(STAGE_TIER_WEIGHTS), min(stage, max(STAGE_TIER_WEIGHTS)))
    weights = STAGE_TIER_WEIGHTS[stage]
    if player is not None:
        wanted = _quest_targets(player, max(weights))
        if wanted and random.random() < QUEST_TARGET_CHANCE:
            return random.choice(wanted)
    tier = random.choices(list(weights), weights=list(weights.values()), k=1)[0]
    pool = [enemy for enemy in enemies if enemy["tier"] == tier]
    return random.choice(pool)


def describe_traits(foe):
    labels = []
    for trait in foe.get("traits", {}):
        label = TRAIT_LABELS.get(trait)
        if label:
            labels.append(label)
    return ", ".join(labels)


def _new_state():
    return {
        "turn": 0,
        "since_smash": 0,
        "charging": False,
        "enraged": False,
        "defending": False,
        "poison_turns": 0,
        "poison_dmg": 0,
        "poison_label": "Racun",
    }


def _damage_foe(foe, raw):
    """Terapkan damage pemain ke musuh (dengan peluang menghindar). Return damage final."""
    dodge = foe.get("traits", {}).get("dodge", 0)
    if dodge and random.random() < dodge:
        console.print(f"[yellow]{foe['name']} menghindar dengan lincah! Seranganmu meleset.[/yellow]")
        return 0
    damage = max(1, raw - foe.get("defense", 0))
    foe["current_hp"] = max(0, foe["current_hp"] - damage)
    return damage


def _player_attack(player, foe):
    weapon_damage = weapons.get(player["weapon"], {}).get("damage", 0)
    raw = (BASE_ATTACK + weapon_damage + player.get("atk", 0)) * random.uniform(0.9, 1.1)
    crit = random.random() < PLAYER_CRIT_CHANCE
    if crit:
        raw *= PLAYER_CRIT_MULT
    damage = _damage_foe(foe, int(raw))
    if damage:
        tag = " [bold yellow]KRITIKAL![/bold yellow]" if crit else ""
        console.print(f"[green]Kamu menyerang {foe['name']} dan memberi {damage} damage.[/green]{tag}")


def _player_skill(player, foe, skill_name):
    skill = skills[skill_name]
    player["sp"] -= skill["cost"]
    raw = int(skill["damage"] * random.uniform(0.95, 1.05))
    damage = _damage_foe(foe, raw)
    if damage:
        console.print(f"[bold magenta]{skill_name}![/bold magenta] Damage: {damage}")


def _enemy_hit(player, foe, state, multiplier=1.0):
    """Satu pukulan musuh. Return damage yang diterima pemain."""
    traits = foe.get("traits", {})
    base = foe["damage"] * multiplier * random.uniform(0.9, 1.1)
    if state["enraged"]:
        base *= ENRAGE_MULTIPLIER
    crit = random.random() < traits.get("crit", 0)
    if crit:
        base *= 1.6
    defense = 0 if traits.get("pierce") else player.get("defense", 0)
    damage = max(1, int(base) - defense)
    if state["defending"]:
        damage = max(1, int(damage * (1 - DEFEND_REDUCTION)))
    player["hp"] = max(0, player["hp"] - damage)

    tag = " [bold yellow]KRITIKAL![/bold yellow]" if crit else ""
    console.print(f"[red]{foe['name']} menyerang. Kamu menerima {damage} damage.[/red]{tag}")

    lifesteal = traits.get("lifesteal", 0)
    if lifesteal and foe["current_hp"] < foe["hp"]:
        healed = min(foe["hp"] - foe["current_hp"], int(damage * lifesteal))
        if healed > 0:
            foe["current_hp"] += healed
            console.print(f"[dim]{foe['name']} menyerap darahmu dan memulihkan {healed} HP.[/dim]")
    return damage


def _enemy_turn(player, foe, state):
    traits = foe.get("traits", {})
    state["turn"] += 1

    regen = traits.get("regen", 0)
    if regen and foe["current_hp"] < foe["hp"]:
        healed = min(regen, foe["hp"] - foe["current_hp"])
        foe["current_hp"] += healed
        console.print(f"[dim]{foe['name']} beregenerasi +{healed} HP.[/dim]")

    threshold = traits.get("enrage")
    if threshold and not state["enraged"] and foe["current_hp"] <= foe["hp"] * threshold:
        state["enraged"] = True
        console.print(f"[bold red]{foe['name']} mengamuk! Serangannya jadi jauh lebih ganas![/bold red]")

    multiplier = 1.0
    cycle = traits.get("charge")
    if cycle and state["charging"]:
        state["charging"] = False
        state["since_smash"] = 0
        multiplier = CHARGE_MULTIPLIER
        console.print(f"[bold red]{foe['name']} melepaskan serangan berat![/bold red]")
    elif cycle and state["since_smash"] >= cycle - 1:
        state["charging"] = True
        console.print(
            f"[bold yellow]{foe['name']} mengumpulkan tenaga untuk serangan berat... "
            f"(Defend sekarang akan sangat membantu!)[/bold yellow]"
        )
        _tick_poison(player, state)
        return
    else:
        state["since_smash"] += 1

    hits = 2 if random.random() < traits.get("double", 0) else 1
    for index in range(hits):
        damage = _enemy_hit(player, foe, state, multiplier * (0.6 if index else 1.0))
        if player["hp"] <= 0:
            return
        if index == 0:
            _apply_on_hit_effects(player, foe, state, damage)
    _tick_poison(player, state)


def _apply_on_hit_effects(player, foe, state, damage):
    traits = foe.get("traits", {})
    steal = traits.get("steal", 0)
    if steal and random.random() < steal and player["gold"] > 0:
        amount = min(player["gold"], random.randint(8, 20))
        player["gold"] -= amount
        console.print(f"[yellow]{foe['name']} merogoh kantongmu dan mencuri {amount} Gold![/yellow]")

    poison = traits.get("poison")
    if poison and random.random() < poison["chance"]:
        state["poison_turns"] = poison["turns"]
        state["poison_dmg"] = poison["dmg"]
        state["poison_label"] = poison["label"]
        console.print(f"[green]Kamu terkena {poison['label']}![/green]")


def _tick_poison(player, state):
    if state["poison_turns"] > 0 and player["hp"] > 0:
        player["hp"] = max(0, player["hp"] - state["poison_dmg"])
        state["poison_turns"] -= 1
        console.print(f"[green]{state['poison_label']} menggerogotimu: -{state['poison_dmg']} HP.[/green]")


def battle(player, enemy, is_boss=False):
    foe = deepcopy(enemy)
    foe["current_hp"] = foe["hp"]
    state = _new_state()

    trait_line = describe_traits(foe)
    intro = foe.get("intro") or f"{foe['name']} menghadang perjalananmu!"
    tampilkan_panel(
        f"[bold red]{foe['name']}[/bold red] — {intro}\n"
        f"HP: {foe['hp']}  •  ATK: {foe['damage']}  •  DEF: {foe.get('defense', 0)}"
        + (f"\n[dim]Sifat: {trait_line}[/dim]" if trait_line else ""),
        judul="BOSS BATTLE" if is_boss else "BATTLE START",
        warna="red",
    )

    while foe["current_hp"] > 0 and player["hp"] > 0:
        state["defending"] = False
        tampilkan_status_ringkas(player, foe, state)
        choice = pilih_menu(
            "Giliranmu — pilih tindakan:",
            ["Attack", "Skill", "Defend", "Open Inventory", "Check Status", "Give Up"],
        )
        used_turn = False

        if choice == "Attack":
            _player_attack(player, foe)
            used_turn = True

        elif choice == "Skill":
            skill_names = list(skills)
            selected = pilih_menu(
                "Pilih skill:",
                [
                    f"{name} — {skills[name]['damage']} DMG / {skills[name]['cost']} SP"
                    for name in skill_names
                ] + ["Kembali"],
            )
            if selected != "Kembali":
                skill_name = selected.split(" — ")[0]
                if player["sp"] < skills[skill_name]["cost"]:
                    console.print("[yellow]SP tidak cukup. Pilih tindakan lain.[/yellow]")
                else:
                    _player_skill(player, foe, skill_name)
                    used_turn = True

        elif choice == "Defend":
            state["defending"] = True
            gained = min(DEFEND_SP_GAIN, player["max_sp"] - player["sp"])
            player["sp"] += gained
            console.print(
                f"[cyan]Kamu bertahan dan mengatur napas. Damage berikutnya berkurang "
                f"{int(DEFEND_REDUCTION * 100)}%"
                + (f", +{gained} SP" if gained else "") + ".[/cyan]"
            )
            used_turn = True

        elif choice == "Open Inventory":
            used_turn = use_potion(player)

        elif choice == "Check Status":
            show_status(player)

        elif choice == "Give Up":
            console.print("[bold red]You can't escape, brochacho.[/bold red]")
            console.print("[dim]Musuh memanfaatkan keraguanmu![/dim]")
            used_turn = True

        if foe["current_hp"] <= 0:
            break

        if used_turn:
            _enemy_turn(player, foe, state)

    if player["hp"] <= 0:
        tampilkan_panel("[bold red]Pandanganmu menggelap... kamu tumbang.[/bold red]", "DEFEAT", "red")
        return False

    console.print(f"[bold green]{foe['name']} berhasil dikalahkan![/bold green]")
    player["kills"] += 1
    player["defeated"].append(foe["name"])
    player["gold"] += foe.get("gold", 0)
    exp = foe.get("exp", 0)
    add_exp(player, exp)

    if is_boss:
        player["boss_kills"] += 1

    reward = f"[yellow]+{foe.get('gold', 0)} Gold[/yellow]  [cyan]+{exp} EXP[/cyan]"
    if random.random() < POTION_DROP_CHANCE:
        add_item(player, "Health Potion", 1)
        reward += "  [green]+1 Health Potion[/green]"
    console.print(reward)

    update_quests(player, foe["name"])
    return True


def preparation(player):
    """Fase persiapan antar-stage. Return 'continue', 'village', atau 'quit'."""
    while True:
        tampilkan_panel(
            f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
            f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]\n"
            "Tarik napas. Periksa perlengkapan sebelum melanjutkan.\n"
            "[dim]Kembali ke desa tidak mengurangi nyawa; progres stage tetap tersimpan.[/dim]",
            judul="PREPARATION PHASE",
            warna="blue",
        )
        choice = pilih_menu(
            "Apa yang ingin kamu lakukan?",
            ["Lanjut", "Cek Inventory", "Cek Status", "Kembali ke Desa", "Give Up"],
        )
        if choice == "Lanjut":
            old_hp, old_sp = player["hp"], player["sp"]
            player["hp"] = min(player["max_hp"], player["hp"] + 20)
            player["sp"] = min(player["max_sp"], player["sp"] + 15)
            console.print(
                f"[green]Rest: +{player['hp'] - old_hp} HP, "
                f"+{player['sp'] - old_sp} SP.[/green]"
            )
            return "continue"
        if choice == "Cek Inventory":
            show_inventory_menu(player)
        elif choice == "Cek Status":
            show_status(player)
        elif choice == "Kembali ke Desa":
            return "village"
        elif choice == "Give Up":
            if konfirmasi("Yakin ingin mengakhiri petualangan?", default=False):
                return "quit"


def show_inventory_menu(player):
    from inventori import show_inventory, use_potion, equip_weapon
    while True:
        show_inventory(player)
        choice = pilih_menu("Inventory:", ["Gunakan Potion", "Ganti Weapon", "Kembali"])
        if choice == "Gunakan Potion":
            use_potion(player)
        elif choice == "Ganti Weapon":
            equip_weapon(player)
        else:
            break
