from copy import deepcopy
from data import skills, weapons
from inventori import use_potion, add_item
from player import show_status, add_exp
from ui import pilih_menu, console, tampilkan_panel, tampilkan_status_ringkas


def battle(player, enemy, is_boss=False):
    foe = deepcopy(enemy)
    foe["current_hp"] = foe["hp"]
    tampilkan_panel(
        f"[bold red]{foe['name']}[/bold red] menghadang perjalananmu!\n"
        f"HP: {foe['hp']}  •  ATK: {foe['damage']}",
        judul="BATTLE START",
        warna="red",
    )

    while foe["current_hp"] > 0 and player["hp"] > 0:
        tampilkan_status_ringkas(player, foe)
        choice = pilih_menu(
            "Giliranmu — pilih tindakan:",
            ["Attack", "Skill", "Open Inventory", "Check Status", "Give Up"],
        )
        used_turn = False

        if choice == "Attack":
            weapon_damage = weapons.get(player["weapon"], {}).get("damage", 0)
            damage = max(1, 20 + weapon_damage + player.get("atk", 0) - foe.get("defense", 0))
            foe["current_hp"] = max(0, foe["current_hp"] - damage)
            console.print(f"[green]Kamu menyerang {foe['name']} dan memberi {damage} damage.[/green]")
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
                skill = skills[skill_name]
                if player["sp"] < skill["cost"]:
                    console.print("[yellow]SP tidak cukup. Pilih tindakan lain.[/yellow]")
                else:
                    player["sp"] -= skill["cost"]
                    damage = max(1, skill["damage"] - foe.get("defense", 0))
                    foe["current_hp"] = max(0, foe["current_hp"] - damage)
                    console.print(f"[bold magenta]{skill_name}![/bold magenta] Damage: {damage}")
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
            incoming = max(1, foe["damage"] - player.get("defense", 0))
            player["hp"] = max(0, player["hp"] - incoming)
            console.print(f"[red]{foe['name']} menyerang. Kamu menerima {incoming} damage.[/red]")

    if player["hp"] <= 0:
        tampilkan_panel("[bold red]Kamu telah tumbang. Perjalanan berakhir.[/bold red]", "DEFEAT", "red")
        return False

    console.print(f"[bold green]{foe['name']} berhasil dikalahkan![/bold green]")
    player["kills"] += 1
    player["defeated"].append(foe["name"])
    player["gold"] += foe.get("gold", 0)
    exp = foe.get("exp", 0)
    add_exp(player, exp)

    if is_boss:
        player["boss_kills"] += 1

    # Reward dasar; item tambahan bisa diperoleh dari event/loot.
    add_item(player, "Health Potion", 1)
    console.print(
        f"[yellow]+{foe.get('gold', 0)} Gold[/yellow]  "
        f"[cyan]+{exp} EXP[/cyan]  [green]+1 Health Potion[/green]"
    )
    return True


def preparation(player):
    while True:
        tampilkan_panel(
            f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
            f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]\n"
            "Tarik napas. Periksa perlengkapan sebelum melanjutkan.",
            judul="PREPARATION PHASE",
            warna="blue",
        )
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
            return True
        if choice == "Cek Inventory":
            show_inventory_menu(player)
        elif choice == "Cek Status":
            show_status(player)
        elif choice == "Give Up":
            return False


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
