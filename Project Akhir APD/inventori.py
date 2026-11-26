from data import weapons, potions
from ui import pilih_menu, console, tampilkan_panel


def jumlah_item(player, nama):
    for item in player["inventory"]:
        if item["name"] == nama:
            return item["qty"]
    return 0


def add_item(player, item_name, amount=1):
    if amount <= 0:
        return
    for item in player["inventory"]:
        if item["name"] == item_name:
            item["qty"] += amount
            return
    player["inventory"].append({"name": item_name, "qty": amount})


def show_inventory(player):
    weapon_lines = []
    for name in player["weapons"]:
        marker = " [equipped]" if name == player["weapon"] else ""
        weapon_lines.append(f"• {name}{marker}")
    potion_lines = [
        f"• {item['name']} x{item['qty']}"
        for item in player["inventory"] if item["qty"] > 0
    ]
    tampilkan_panel(
        "[bold]WEAPONS[/bold]\n" + ("\n".join(weapon_lines) or "Belum ada senjata.") +
        "\n\n[bold]ITEMS[/bold]\n" + ("\n".join(potion_lines) or "Tas kosong."),
        judul="INVENTORY",
        warna="magenta",
    )


def use_potion(player):
    available = [
        item["name"] for item in player["inventory"]
        if item["qty"] > 0 and item["name"] in potions
    ]
    if not available:
        console.print("[yellow]Kamu tidak memiliki potion.[/yellow]")
        return False

    choices = []
    for name in available:
        count = jumlah_item(player, name)
        choices.append(f"{name} (x{count})")
    choices.append("Kembali")
    selected = pilih_menu("Pilih potion:", choices)
    if selected == "Kembali":
        return False
    name = selected.split(" (x")[0]
    potion = potions[name]

    if "heal" in potion:
        if player["hp"] >= player["max_hp"]:
            console.print("[yellow]HP sudah penuh; potion tidak digunakan.[/yellow]")
            return False
        before = player["hp"]
        player["hp"] = min(player["max_hp"], player["hp"] + potion["heal"])
        restored = player["hp"] - before
        console.print(f"[green]HP pulih {restored}.[/green]")
    elif "restore" in potion:
        if player["sp"] >= player["max_sp"]:
            console.print("[yellow]SP sudah penuh; potion tidak digunakan.[/yellow]")
            return False
        before = player["sp"]
        player["sp"] = min(player["max_sp"], player["sp"] + potion["restore"])
        restored = player["sp"] - before
        console.print(f"[cyan]SP pulih {restored}.[/cyan]")

    for item in player["inventory"]:
        if item["name"] == name:
            item["qty"] -= 1
            if item["qty"] <= 0:
                player["inventory"].remove(item)
            break
    return True


def equip_weapon(player):
    owned = [name for name in player["weapons"] if name in weapons]
    if not owned:
        console.print("[yellow]Kamu belum memiliki weapon.[/yellow]")
        return False
    choices = [
        f"{name} (+{weapons[name]['damage']} damage)"
        for name in owned
    ] + ["Kembali"]
    selected = pilih_menu("Pilih weapon:", choices)
    if selected == "Kembali":
        return False
    name = selected.split(" (+")[0]
    player["weapon"] = name
    console.print(f"[green]{name} berhasil digunakan.[/green]")
    return True
