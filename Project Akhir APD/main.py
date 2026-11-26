import random
from data import enemies, boss
from player import create_player, show_status, ensure_player_fields
from battle import battle, preparation
from leaderboard import leaderboard_menu, add_leaderboard
from events import random_event, ambush_event
from ui import pilih_menu, tampilkan_judul, tampilkan_panel, console
from config import ADVENTURE_STAGES, ENCOUNTER_WEIGHTS


def run_random_encounter(player):
    """Random encounter: battle atau event non-combat."""
    encounter = random.choices(
        ["battle", "event"],
        weights=[
            ENCOUNTER_WEIGHTS["battle"],
            ENCOUNTER_WEIGHTS["event"],
        ],
        k=1,
    )[0]

    if encounter == "battle":
        enemy = random.choice(enemies)
        return "won" if battle(player, enemy) else "defeat"

    result = random_event(player)
    if result == "battle":
        return "won"
    if result == "defeat" or player["hp"] <= 0:
        return "defeat"
    return "event"


def adventure_report(player, result):
    tampilkan_panel(
        f"Adventurer: [bold]{player['name']}[/bold]\n"
        f"Result: [bold]{result}[/bold]\n"
        f"Enemies defeated: {player['kills']}\n"
        f"Bosses defeated: {player['boss_kills']}\n"
        f"Events discovered: {player['events_found']}\n"
        f"EXP: {player['exp']}\n"
        f"Gold: {player['gold']}",
        judul="ADVENTURE REPORT",
        warna="gold1" if result == "Victory" else "red",
    )


def start_adventure():
    player = create_player()
    result = "Defeat"

    tampilkan_panel(
        "Jalan di hadapanmu bercabang menjadi banyak kemungkinan.\n"
        "Ada monster, orang asing, harta karun, dan bahaya yang belum diketahui.",
        judul="THE JOURNEY BEGINS",
        warna="gold1",
    )

    for stage in range(1, ADVENTURE_STAGES + 1):
        player["adventure_stage"] = stage
        tampilkan_panel(
            f"Chapter Route  •  Stage {stage}/{ADVENTURE_STAGES}\n"
            "Perjalanan berlanjut...",
            judul="THE FORGOTTEN ROAD",
            warna="cyan",
        )

        outcome = run_random_encounter(player)
        if outcome == "defeat" or player["hp"] <= 0:
            result = "Defeat"
            break

        # Preparation diberikan setelah battle maupun event agar ritme perjalanan tidak monoton.
        if not preparation(player):
            result = "Abandoned"
            break
    else:
        tampilkan_panel(
            "Di ujung perjalanan, bayangan raksasa menutupi langit.\n"
            "Ancient Dragon telah menunggumu.",
            judul="FINAL ENCOUNTER",
            warna="red",
        )
        won = battle(player, boss, is_boss=True)
        result = "Victory" if won else "Defeat"

    add_leaderboard(player, result)
    adventure_report(player, result)
    console.input("\n[dim]Tekan Enter untuk kembali ke menu utama...[/dim]")


def main():
    while True:
        tampilkan_judul()
        console.print("[bold]Selamat datang, petualang.[/bold]")
        console.print("[dim]Dunia menantikan kisah yang akan kamu tinggalkan.[/dim]\n")

        choice = pilih_menu(
            "Pilih menu utama:",
            ["Mulai Petualangan Baru", "Lihat Leaderboard", "Keluar"],
        )
        if choice == "Mulai Petualangan Baru":
            start_adventure()
        elif choice == "Lihat Leaderboard":
            leaderboard_menu()
        else:
            tampilkan_panel(
                "[bold gold1]May your legacy never fade.[/bold gold1]",
                judul="UNTIL WE MEET AGAIN",
                warna="gold1",
            )
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]Game dihentikan. Sampai jumpa, petualang.[/yellow]")
