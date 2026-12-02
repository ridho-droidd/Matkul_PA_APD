import random
from copy import deepcopy
from config import (
    BASE_ATTACK, PLAYER_CRIT_CHANCE, PLAYER_CRIT_MULT,
    POTION_DROP_CHANCE, DEFEND_REDUCTION, DEFEND_SP_GAIN, QUEST_TARGET_CHANCE,
    MULTIHIT_DEFENSE_FACTOR,
)
from data import (
    class_skills, weapons, enemies, quests_by_id, TRAIT_LABELS, CHARGE_MULTIPLIER, ENRAGE_MULTIPLIER,
)
from inventori import use_potion, add_item
from player import show_status, add_exp
from quests import update_quests
from settings import tier_weights_for, mid_camp_stage
from ui import (
    pilih_menu, console, tampilkan_panel, tampilkan_status_ringkas, konfirmasi,
    segarkan, tekan_enter,
)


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
    weights = tier_weights_for(stage)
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


def _damage_foe(foe, hits):
    """Terapkan damage pemain ke musuh (dengan peluang menghindar).
    hits = daftar damage mentah per hit. Satu hit: dikurangi DEF penuh.
    Multi-hit: tiap hit dikurangi sebagian DEF (MULTIHIT_DEFENSE_FACTOR). Return damage final."""
    dodge = foe.get("traits", {}).get("dodge", 0)
    if dodge and random.random() < dodge:
        console.print(f"[yellow]{foe['name']} menghindar dengan lincah! Seranganmu meleset.[/yellow]")
        return 0
    defense = foe.get("defense", 0)
    if len(hits) == 1:
        damage = max(1, hits[0] - defense)
    else:
        per_hit = int(defense * MULTIHIT_DEFENSE_FACTOR)
        damage = sum(max(1, hit - per_hit) for hit in hits)
    foe["current_hp"] = max(0, foe["current_hp"] - damage)
    return damage


def _player_attack(player, foe):
    weapon_damage = weapons.get(player["weapon"], {}).get("damage", 0)
    raw = (BASE_ATTACK + weapon_damage + player.get("atk", 0)) * random.uniform(0.9, 1.1)
    crit = random.random() < player.get("crit_chance", PLAYER_CRIT_CHANCE)
    if crit:
        raw *= PLAYER_CRIT_MULT
    damage = _damage_foe(foe, [int(raw)])
    if damage:
        tag = " [bold yellow]KRITIKAL![/bold yellow]" if crit else ""
        console.print(f"[green]Kamu menyerang {foe['name']} dan memberi {damage} damage.[/green]{tag}")


def _skills_of(player):
    return class_skills.get(player.get("class", "Warrior"), class_skills["Warrior"])


def _skill_label(name, skill, level):
    dmg = f"{skill['damage']}x{skill['hits']}" if skill.get("hits", 1) > 1 else f"{skill['damage']}"
    if skill.get("crit"):
        dmg += " (crit pasti)"
    if level < skill.get("unlock", 1):
        return f"{name} - terkunci, terbuka di Level {skill['unlock']}"
    return f"{name} - {dmg} DMG / {skill['cost']} SP"


def _player_skill(player, foe, skill_name, skill):
    player["sp"] -= skill["cost"]
    hits = skill.get("hits", 1)
    rolls = [int(skill["damage"] * random.uniform(0.95, 1.05)) for _ in range(hits)]
    damage = _damage_foe(foe, rolls)  # dodge dicek sekali untuk seluruh skill
    if damage:
        tag = " [bold yellow]KRITIKAL![/bold yellow]" if skill.get("crit") else ""
        detail = f" ({hits} hit)" if hits > 1 else ""
        console.print(f"[bold magenta]{skill_name}![/bold magenta]{detail} Damage: {damage}{tag}")


def _enemy_hit(player, foe, state, multiplier=1.0):
    """Satu pukulan musuh. Return damage yang diterima pemain."""
    traits = foe.get("traits", {})
    if random.random() < player.get("dodge_chance", 0):
        console.print(f"[cyan]Kamu menghindari serangan {foe['name']}![/cyan]")
        return 0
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
        if index == 0 and damage > 0:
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


def _header_battle(foe, is_boss, pembuka=False):
    """Panel ringkas musuh di bagian atas layar battle."""
    trait_line = describe_traits(foe)
    teks = f"[bold red]{foe['name']}[/bold red]"
    if pembuka:
        teks += " — " + (foe.get("intro") or f"{foe['name']} menghadang perjalananmu!")
    teks += f"\nHP: {foe['hp']}  •  ATK: {foe['damage']}  •  DEF: {foe.get('defense', 0)}"
    if trait_line:
        teks += f"\n[dim]Sifat: {trait_line}[/dim]"
    tampilkan_panel(teks, judul="BOSS BATTLE" if is_boss else "BATTLE", warna="red")


def battle(player, enemy, is_boss=False):
    foe = deepcopy(enemy)
    foe["current_hp"] = foe["hp"]
    state = _new_state()
    pertama = True

    while foe["current_hp"] > 0 and player["hp"] > 0:
        state["defending"] = False

        def status():
            tampilkan_status_ringkas(player, foe, state)

        if pertama:
            # Layar sebelumnya (judul stage / ambush / final encounter) masih relevan: jangan di-clear.
            segarkan(
                header=lambda: _header_battle(foe, is_boss, pembuka=True),
                ulang=False, setelah=status, bersih=False,
            )
            pertama = False
        else:
            # Tiap giliran: layar bersih, hanya log giliran sebelumnya + status terkini.
            segarkan(
                header=lambda: _header_battle(foe, is_boss),
                ulang=True, setelah=status,
            )

        choice = pilih_menu(
            "Giliranmu — pilih tindakan:",
            ["Attack", "Skill", "Defend", "Open Inventory", "Check Status", "Give Up"],
        )
        used_turn = False

        if choice == "Attack":
            _player_attack(player, foe)
            used_turn = True

        elif choice == "Skill":
            daftar = _skills_of(player)
            labels = {
                _skill_label(name, sk, player["level"]): name for name, sk in daftar.items()
            }
            selected = pilih_menu("Pilih skill:", list(labels) + ["Kembali"])
            if selected != "Kembali":
                skill_name = labels[selected]
                skill = daftar[skill_name]
                if player["level"] < skill.get("unlock", 1):
                    console.print(f"[yellow]{skill_name} baru terbuka di Level {skill['unlock']}.[/yellow]")
                elif player["sp"] < skill["cost"]:
                    console.print("[yellow]SP tidak cukup. Pilih tindakan lain.[/yellow]")
                else:
                    _player_skill(player, foe, skill_name, skill)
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
    tekan_enter()
    return True


def preparation(player):
    """Fase persiapan antar-stage. Return 'continue' atau 'quit'.
    Kembali ke desa TIDAK bisa dari sini; hanya lewat event Camp acak di perjalanan."""

    camp = mid_camp_stage()
    info_camp = (
        f"Kembali ke desa hanya bisa lewat Camp di Stage {camp}."
        if camp else "Tidak ada Camp untuk pulang di ekspedisi sependek ini."
    )

    def header():
        tampilkan_panel(
            f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
            f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]\n"
            "Tarik napas. Periksa perlengkapan sebelum melanjutkan.\n"
            f"[dim]{info_camp}[/dim]",
            judul="PREPARATION PHASE",
            warna="blue",
        )

    ulang = False
    while True:
        segarkan(header=header, ulang=ulang)
        ulang = True
        choice = pilih_menu(
            "Apa yang ingin kamu lakukan?",
            ["Lanjut", "Cek Inventory", "Cek Status", "Give Up"],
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
            ulang = False
        elif choice == "Cek Status":
            show_status(player)
        elif choice == "Give Up":
            if konfirmasi("Yakin ingin mengakhiri petualangan?", default=False):
                return "quit"


def show_inventory_menu(player):
    from inventori import show_inventory, use_potion, equip_weapon
    ulang = False
    while True:
        segarkan(header=lambda: show_inventory(player), ulang=ulang)
        ulang = True
        choice = pilih_menu("Inventory:", ["Gunakan Potion", "Ganti Weapon", "Kembali"])
        if choice == "Gunakan Potion":
            use_potion(player)
        elif choice == "Ganti Weapon":
            equip_weapon(player)
        else:
            console.ambil_catatan()
            break
