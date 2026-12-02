import random
from data import potions, weapons
from inventori import add_item
from battle import battle, pick_enemy, show_inventory_menu
from config import MID_CAMP_HEAL_RATIO
from ui import pilih_menu, console, tampilkan_panel, segarkan, input_jumlah


def random_event(player):
    """Memilih satu event acak dan menjalankan konsekuensinya.
    Return 'peaceful', 'battle' (menang ambush), atau 'defeat'."""
    events = [
        ("Roadside Shrine", roadside_shrine, 14),
        ("Abandoned Chest", abandoned_chest, 18),
        ("Wandering Merchant", wandering_merchant, 18),
        ("Lost Traveller", lost_traveller, 14),
        ("Hidden Trap", hidden_trap, 14),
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
    catalog[f"Iron Weapon — {weapons['Iron Weapon']['price']} Gold"] = (
        "Iron Weapon", weapons["Iron Weapon"]["price"], "weapon"
    )
    selected = pilih_menu("Apa yang ingin dibeli?", list(catalog) + ["Pergi"])
    if selected == "Pergi":
        console.print("[dim]Pedagang mengangguk dan melanjutkan perjalanannya.[/dim]")
        return "peaceful"

    name, price, kind = catalog[selected]
    if kind == "item":
        maksimal = player["gold"] // price
        if maksimal == 0:
            console.print("[red]Gold kamu tidak cukup.[/red]")
            return "peaceful"
        jumlah = input_jumlah(f"Berapa {name} yang ingin dibeli", maksimal)
        if jumlah == 0:
            console.print("[dim]Pembelian dibatalkan.[/dim]")
        else:
            player["gold"] -= price * jumlah
            add_item(player, name, jumlah)
            console.print(f"[green]Berhasil membeli {jumlah}x {name}! (-{price * jumlah} Gold)[/green]")
        return "peaceful"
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
    """Event Camp tetap di stage Camp tengah jalan: pulihkan 25% HP & SP maksimum.
    Satu-satunya tempat di dalam hutan untuk memilih kembali ke desa.
    Kalau pulang, ekspedisi berikutnya dimulai lagi dari Stage 1.
    Return 'village' atau 'peaceful'."""
    before_hp, before_sp = player["hp"], player["sp"]
    player["hp"] = min(player["max_hp"], player["hp"] + int(player["max_hp"] * MID_CAMP_HEAL_RATIO))
    player["sp"] = min(player["max_sp"], player["sp"] + int(player["max_sp"] * MID_CAMP_HEAL_RATIO))
    persen = int(MID_CAMP_HEAL_RATIO * 100)

    def tampil():
        tampilkan_panel(
            "Kamu menemukan tempat berkemah yang cukup aman. Sisa api unggun masih hangat.\n"
            f"[green]Kamu beristirahat sejenak. {persen}% tenagamu pulih: "
            f"+{player['hp'] - before_hp} HP, +{player['sp'] - before_sp} SP.[/green]\n"
            f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
            f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]\n"
            "[dim]Ini kesempatanmu pulang ke desa tanpa kehilangan nyawa. "
            "Tapi ekspedisi berikutnya akan dimulai lagi dari Stage 1.[/dim]",
            judul="CAMP",
            warna="green",
        )

    tampil()
    while True:
        choice = pilih_menu(
            "Apa langkahmu selanjutnya?",
            ["Lanjutkan perjalanan", "Kembali ke Desa", "Periksa Inventory"],
        )
        if choice == "Kembali ke Desa":
            console.print("[dim]Kamu memadamkan api unggun dan berjalan pulang menuju desa.[/dim]")
            return "village"
        if choice == "Periksa Inventory":
            show_inventory_menu(player)
            segarkan(header=tampil, ulang=False)
        else:
            console.print("[dim]Kamu memadamkan api unggun dan melanjutkan perjalanan.[/dim]")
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
