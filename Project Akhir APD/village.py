from config import INN_PRICE
from data import potions, weapons
from battle import show_inventory_menu
from inventori import add_item
from player import show_status
from quests import quest_board, is_complete
from ui import pilih_menu, console, tampilkan_panel, konfirmasi, lives_text, segarkan, input_jumlah

VILLAGE_NAME = "Ashbrook"


def potion_shop(player):
    def header():
        tampilkan_panel(
            "[italic]\"Selamat datang! Ramuan segar, baru diracik pagi ini.\"[/italic]\n"
            "[dim]— Mira, apoteker desa[/dim]",
            judul="TOKO POTION",
            warna="green",
        )
        console.print(f"Gold kamu: [yellow]{player['gold']}[/yellow]")

    ulang = False
    while True:
        segarkan(header=header, ulang=ulang)
        ulang = True
        labels = {
            f"{name} — {data['cost']} Gold ({data['description']})": name
            for name, data in potions.items()
        }
        selected = pilih_menu("Apa yang ingin dibeli?", list(labels) + ["Keluar"])
        if selected == "Keluar":
            console.ambil_catatan()
            return
        name = labels[selected]
        price = potions[name]["cost"]
        maksimal = player["gold"] // price  # jumlah paling banyak yang mampu dibeli
        if maksimal == 0:
            console.print("[red]Gold kamu tidak cukup.[/red]")
            continue
        jumlah = input_jumlah(f"Berapa {name} yang ingin dibeli", maksimal)
        if jumlah == 0:
            console.print("[dim]Pembelian dibatalkan.[/dim]")
            continue
        total = price * jumlah
        player["gold"] -= total
        add_item(player, name, jumlah)
        console.print(f"[green]Berhasil membeli {jumlah}x {name}! (-{total} Gold)[/green]")


def blacksmith(player):
    def header():
        tampilkan_panel(
            "[italic]\"Baja yang baik menyelamatkan nyawa. Lihat-lihat dulu, Nak.\"[/italic]\n"
            "[dim]— Brant, pandai besi desa[/dim]",
            judul="BLACKSMITH",
            warna="red",
        )
        console.print(
            f"Gold kamu: [yellow]{player['gold']}[/yellow]  •  "
            f"Senjata terpasang: [bold]{player['weapon']}[/bold]"
        )

    ulang = False
    while True:
        segarkan(header=header, ulang=ulang)
        ulang = True
        labels = {}
        for name, data in weapons.items():
            if data["price"] <= 0:
                continue
            if name == player["weapon"]:
                status = "dipakai"
            elif name in player["weapons"]:
                status = "dimiliki"
            else:
                status = f"{data['price']} Gold"
            labels[f"{name} (+{data['damage']} DMG) — {status}"] = name
        selected = pilih_menu("Senjata mana yang ingin dibeli?", list(labels) + ["Keluar"])
        if selected == "Keluar":
            console.ambil_catatan()
            return
        name = labels[selected]
        data = weapons[name]
        if name in player["weapons"]:
            if name != player["weapon"] and konfirmasi(f"Pakai {name}?"):
                player["weapon"] = name
                console.print(f"[green]{name} sekarang terpasang.[/green]")
            else:
                console.print("[yellow]Kamu sudah memiliki senjata ini.[/yellow]")
            continue
        if player["gold"] < data["price"]:
            console.print("[red]Gold kamu tidak cukup.[/red]")
            continue
        player["gold"] -= data["price"]
        player["weapons"].append(name)
        console.print(f"[green]Berhasil membeli {name}! (-{data['price']} Gold)[/green]")
        current = weapons.get(player["weapon"], {}).get("damage", 0)
        if data["damage"] > current:
            player["weapon"] = name
            console.print(f"[green]{name} otomatis dipakai (lebih kuat dari senjata sebelumnya).[/green]")


def inn(player):
    if player["hp"] >= player["max_hp"] and player["sp"] >= player["max_sp"]:
        console.print("[yellow]Kamu sudah segar bugar. Tidak perlu menginap.[/yellow]")
        return
    if player["gold"] < INN_PRICE:
        console.print(f"[red]Menginap butuh {INN_PRICE} Gold.[/red]")
        return
    if konfirmasi(f"Menginap seharga {INN_PRICE} Gold untuk memulihkan HP & SP penuh?"):
        player["gold"] -= INN_PRICE
        player["hp"], player["sp"] = player["max_hp"], player["max_sp"]
        console.print(f"[green]Kamu tidur nyenyak. HP dan SP pulih penuh. (-{INN_PRICE} Gold)[/green]")


def _header_village(player):
    ready = sum(1 for entry in player["quests"]["active"] if is_complete(entry))
    quest_note = f"  [bold gold1]({ready} misi siap diserahkan!)[/bold gold1]" if ready else ""
    tampilkan_panel(
        f"Desa [bold]{VILLAGE_NAME}[/bold] — asap dapur mengepul dan warga saling menyapa.\n"
        f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
        f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]   "
        f"Gold: [yellow]{player['gold']}[/yellow]   Nyawa: {lives_text(player)}"
        f"{quest_note}",
        judul="DESA ASHBROOK",
        warna="gold1",
    )


def village_menu(player):
    """Hub desa. Return 'expedition' atau 'quit'."""
    ulang = False
    while True:
        segarkan(header=lambda: _header_village(player), ulang=ulang)
        ulang = True
        # Ekspedisi selalu dimulai dari Stage 1 setiap keluar dari desa.
        go_label = "Masuk ke Hutan Terlupakan"
        choice = pilih_menu(
            "Apa yang ingin kamu lakukan?",
            [go_label, "Toko Potion", "Blacksmith", "Papan Misi", "Penginapan",
             "Inventory", "Status", "Akhiri Petualangan"],
        )
        if choice == go_label:
            console.ambil_catatan()
            return "expedition"
        if choice == "Toko Potion":
            potion_shop(player)
            ulang = False
        elif choice == "Blacksmith":
            blacksmith(player)
            ulang = False
        elif choice == "Papan Misi":
            quest_board(player)
            ulang = False
        elif choice == "Inventory":
            show_inventory_menu(player)
            ulang = False
        elif choice == "Penginapan":
            inn(player)
        elif choice == "Status":
            show_status(player)
        elif choice == "Akhiri Petualangan":
            if konfirmasi("Yakin ingin mengakhiri petualangan?", default=False):
                console.ambil_catatan()
                return "quit"
