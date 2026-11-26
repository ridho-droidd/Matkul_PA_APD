import random
from data import potions, weapons
from inventori import add_item
from battle import battle, pick_enemy
from ui import pilih_menu, console, tampilkan_panel


def random_event(player):
    """Memilih satu event acak dan menjalankan konsekuensinya.
    Return 'peaceful', 'battle' (menang ambush), atau 'defeat'."""
    events = [
        ("Roadside Shrine", roadside_shrine, 14),
        ("Abandoned Chest", abandoned_chest, 18),
        ("Wandering Merchant", wandering_merchant, 18),
        ("Lost Traveller", lost_traveller, 14),
        ("Hidden Trap", hidden_trap, 14),
        ("Quiet Camp", quiet_camp, 10),
        ("Ambush!", ambush_event, 12),
    ]
    title, handler, _ = random.choices(
        events, weights=[event[2] for event in events], k=1
    )[0]
    player["events_found"] += 1
    tampilkan_panel(
        f"[bold gold1]Kamu menemukan sesuatu: {title}[/bold gold1]\n"
        "[dim]Tidak semua kejadian di perjalanan harus berakhir dengan pertarungan.[/dim]",
        judul="RANDOM EVENT",
        warna="gold1",
    )
    return handler(player)


def roadside_shrine(player):
    choice = pilih_menu(
        "Sebuah altar tua memancarkan cahaya redup.",
        ["Berdoa untuk memulihkan HP", "Meditasi untuk memulihkan SP", "Meninggalkan altar"],
    )
    if choice == "Berdoa untuk memulihkan HP":
        before = player["hp"]
        player["hp"] = min(player["max_hp"], player["hp"] + 45)
        console.print(f"[green]Altar memulihkan {player['hp'] - before} HP.[/green]")
    elif choice == "Meditasi untuk memulihkan SP":
        before = player["sp"]
        player["sp"] = min(player["max_sp"], player["sp"] + 35)
        console.print(f"[cyan]Kamu memulihkan {player['sp'] - before} SP.[/cyan]")
    else:
        console.print("[dim]Kamu melanjutkan perjalanan.[/dim]")
    return "peaceful"


def abandoned_chest(player):
    choice = pilih_menu(
        "Peti tua tergeletak di pinggir jalan. Engselnya berkarat.",
        ["Membuka peti", "Membiarkannya"],
    )
    if choice == "Membiarkannya":
        console.print("[dim]Kamu memilih untuk tidak mengambil risiko.[/dim]")
        return "peaceful"

    roll = random.random()
    if roll < 0.60:
        gold = random.randint(25, 90)
        player["gold"] += gold
        console.print(f"[bold yellow]Beruntung! Kamu menemukan {gold} Gold.[/bold yellow]")
        if random.random() < 0.30:
            add_item(player, "Mana Potion", 1)
            console.print("[cyan]Di dalam peti juga ada 1 Mana Potion.[/cyan]")
    else:
        damage = random.randint(12, 35)
        player["hp"] = max(1, player["hp"] - damage)
        console.print(f"[red]Peti itu ternyata jebakan! Kamu kehilangan {damage} HP.[/red]")
    return "peaceful"


def wandering_merchant(player):
    tampilkan_panel(
        "Seorang pedagang keliling menawarkan barang-barang sebelum malam tiba.",
        judul="TRAVELLING MERCHANT",
        warna="yellow",
    )
    catalog = {}
    for name in ("Health Potion", "Greater Health Potion", "Mana Potion"):
        catalog[f"{name} — {potions[name]['cost']} Gold"] = (name, potions[name]["cost"], "item")
    catalog[f"Iron Sword — {weapons['Iron Sword']['price']} Gold"] = (
        "Iron Sword", weapons["Iron Sword"]["price"], "weapon"
    )
    selected = pilih_menu("Apa yang ingin dibeli?", list(catalog) + ["Pergi"])
    if selected == "Pergi":
        console.print("[dim]Pedagang mengangguk dan melanjutkan perjalanannya.[/dim]")
        return "peaceful"

    name, price, kind = catalog[selected]
    if player["gold"] < price:
        console.print("[red]Gold kamu tidak cukup.[/red]")
    elif kind == "weapon" and name in player["weapons"]:
        console.print("[yellow]Kamu sudah memiliki senjata ini.[/yellow]")
    else:
        player["gold"] -= price
        if kind == "item":
            add_item(player, name, 1)
        else:
            player["weapons"].append(name)
        console.print(f"[green]Berhasil membeli {name}! (-{price} Gold)[/green]")
    return "peaceful"


def lost_traveller(player):
    choice = pilih_menu(
        "Seorang pengelana tersesat meminta bantuan.",
        ["Memberinya 20 Gold", "Menolak dengan sopan"],
    )
    if choice == "Memberinya 20 Gold":
        if player["gold"] >= 20:
            player["gold"] -= 20
            reward = random.choice(["Health Potion", "Mana Potion"])
            add_item(player, reward, 1)
            console.print(
                f"[green]Pengelana berterima kasih dan memberimu 1 {reward}.[/green]"
            )
        else:
            console.print("[yellow]Gold kamu tidak cukup untuk membantu.[/yellow]")
    else:
        console.print("[dim]Kamu berharap ia segera menemukan jalan pulang.[/dim]")
    return "peaceful"


def hidden_trap(player):
    choice = pilih_menu(
        "Kamu melihat kawat tipis hampir tak terlihat di antara pepohonan.",
        ["Mencoba menjinakkan", "Mencari jalan memutar"],
    )
    if choice == "Mencari jalan memutar":
        console.print("[green]Kamu berhasil menghindari jebakan.[/green]")
        return "peaceful"

    if random.random() < 0.65:
        gold = random.randint(10, 35)
        player["gold"] += gold
        console.print(f"[green]Kamu menjinakkan mekanisme dan menemukan {gold} Gold.[/green]")
    else:
        damage = random.randint(15, 30)
        player["hp"] = max(1, player["hp"] - damage)
        console.print(f"[red]Jebakan aktif! Kamu kehilangan {damage} HP.[/red]")
    return "peaceful"


def quiet_camp(player):
    choice = pilih_menu(
        "Kamu menemukan tempat berkemah yang cukup aman.",
        ["Beristirahat", "Mengumpulkan kayu lalu pergi"],
    )
    if choice == "Beristirahat":
        before_hp, before_sp = player["hp"], player["sp"]
        player["hp"] = min(player["max_hp"], player["hp"] + 35)
        player["sp"] = min(player["max_sp"], player["sp"] + 25)
        console.print(
            f"[green]Istirahat memulihkan {player['hp'] - before_hp} HP "
            f"dan {player['sp'] - before_sp} SP.[/green]"
        )
    else:
        gold = random.randint(5, 20)
        player["gold"] += gold
        console.print(f"[yellow]Kamu menemukan barang kecil senilai {gold} Gold.[/yellow]")
    return "peaceful"


def ambush_event(player):
    """Encounter khusus: event berubah menjadi battle."""
    enemy = pick_enemy(player.get("adventure_stage", 0) + 1, player)
    tampilkan_panel(
        "Suara ranting patah terdengar dari belakangmu. Sesuatu menyerang!",
        judul="AMBUSH!",
        warna="red",
    )
    return "battle" if battle(player, enemy) else "defeat"
