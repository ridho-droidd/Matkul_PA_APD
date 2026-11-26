import random
from data import bosses
from player import create_player, lose_life
from battle import battle, preparation, pick_enemy, show_inventory_menu
from leaderboard import leaderboard_menu, add_leaderboard
from events import random_event
from village import village_menu, VILLAGE_NAME
from ui import pilih_menu, tampilkan_judul, tampilkan_panel, console, lives_text
from config import ADVENTURE_STAGES, ENCOUNTER_WEIGHTS, CAMP_HEAL_RATIO, MAX_LIVES


def run_random_encounter(player, stage):
    """Random encounter: battle atau event non-combat. Return 'won', 'event', atau 'defeat'."""
    encounter = random.choices(
        ["battle", "event"],
        weights=[
            ENCOUNTER_WEIGHTS["battle"],
            ENCOUNTER_WEIGHTS["event"],
        ],
        k=1,
    )[0]

    if encounter == "battle":
        enemy = pick_enemy(stage, player)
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
        f"Nyawa tersisa: {lives_text(player)}\n"
        f"Enemies defeated: {player['kills']}\n"
        f"Bosses defeated: {player['boss_kills']}\n"
        f"Quests completed: {len(player['quests']['completed'])}\n"
        f"Events discovered: {player['events_found']}\n"
        f"EXP: {player['exp']}\n"
        f"Gold: {player['gold']}",
        judul="ADVENTURE REPORT",
        warna="gold1" if result == "Victory" else "red",
    )


def handle_defeat(player):
    """Kalah di hutan. Return 'rescued' (kembali ke desa) atau 'dead'."""
    if lose_life(player):
        tampilkan_panel(
            "Semuanya gelap...\n\n"
            "Saat kamu terbangun, aroma kayu bakar dan kain basah di dahimu menyambutmu. "
            "Seorang penebang kayu menemukanmu [bold]pingsan di tengah hutan[/bold] "
            f"dan membawamu kembali ke desa {VILLAGE_NAME}.\n\n"
            f"[yellow]Nyawa tersisa: {lives_text(player)}[/yellow]  "
            "[dim](Satu kekalahan lagi, dan tidak akan ada yang menemukanmu.)[/dim]\n"
            "[dim]Ekspedisi harus dimulai dari awal.[/dim]",
            judul="DISELAMATKAN",
            warna="yellow",
        )
        return "rescued"
    tampilkan_panel(
        "Kali ini tidak ada yang lewat.\n"
        "Hutan Terlupakan menelan kisahmu, dan namamu perlahan memudar dari ingatan warga desa.",
        judul="GAME OVER",
        warna="red",
    )
    return "dead"


def camp_before_boss(player, boss):
    """Event tetap: berkemah sebelum melawan boss terakhir (HP & SP pulih penuh)."""
    tampilkan_panel(
        "Di ujung jalan, sebuah api unggun tua masih menyala di antara akar pohon raksasa. "
        "Beberapa petualang sebelummu pernah beristirahat di sini.\n"
        f"[italic]{boss['camp_hint']}[/italic]\n\n"
        "[dim]Inilah tempat terakhir untuk bersiap sebelum pertarungan penentu.[/dim]",
        judul="CAMP TERAKHIR",
        warna="green",
    )
    # Event tetap: pemulihan penuh otomatis saat tiba di camp.
    before_hp, before_sp = player["hp"], player["sp"]
    player["hp"] = min(player["max_hp"], player["hp"] + int(player["max_hp"] * CAMP_HEAL_RATIO))
    player["sp"] = min(player["max_sp"], player["sp"] + int(player["max_sp"] * CAMP_HEAL_RATIO))
    console.print(
        f"[bold green]Kamu beristirahat di dekat api unggun. "
        f"+{player['hp'] - before_hp} HP, +{player['sp'] - before_sp} SP — HP & SP pulih penuh.[/bold green]"
    )
    while True:
        choice = pilih_menu("Siap menghadapi boss?", ["Periksa Inventory", "Hadapi Boss"])
        if choice == "Periksa Inventory":
            show_inventory_menu(player)
        else:
            return


def run_expedition(player):
    """Satu ekspedisi ke hutan.
    Return 'victory', 'rescued', 'dead', 'village' (mundur sukarela), atau 'quit'."""
    boss = next(b for b in bosses if b["name"] == player["boss"])

    start = player["adventure_stage"] + 1
    for stage in range(start, ADVENTURE_STAGES + 1):
        tampilkan_panel(
            f"Chapter Route  •  Stage {stage}/{ADVENTURE_STAGES}\n"
            "Perjalanan berlanjut...",
            judul="THE FORGOTTEN ROAD",
            warna="cyan",
        )

        outcome = run_random_encounter(player, stage)
        if outcome == "defeat" or player["hp"] <= 0:
            return handle_defeat(player)

        player["adventure_stage"] = stage

        # Preparation diberikan setelah battle maupun event agar ritme perjalanan tidak monoton.
        action = preparation(player)
        if action == "village":
            return "village"
        if action == "quit":
            return "quit"

    camp_before_boss(player, boss)

    tampilkan_panel(
        f"{boss['intro']}\n[bold red]{boss['name']} adalah penguasa terakhir Hutan Terlupakan.[/bold red]",
        judul="FINAL ENCOUNTER",
        warna="red",
    )
    if battle(player, boss, is_boss=True):
        return "victory"
    return handle_defeat(player)


def start_adventure():
    player = create_player()
    player["boss"] = random.choice(bosses)["name"]
    result = "Defeat"

    tampilkan_panel(
        f"Kamu tiba di desa [bold]{VILLAGE_NAME}[/bold], pintu gerbang menuju Hutan Terlupakan.\n"
        "Warga bercerita tentang monster yang kian berani, dan sesuatu yang jauh lebih besar "
        "bersembunyi di jantung hutan.\n\n"
        "[dim]Belanja di toko, tempa senjatamu, dan ambil misi dari papan desa sebelum berangkat.\n"
        f"Kamu punya {MAX_LIVES} nyawa. Kalau tumbang di hutan, seseorang mungkin akan menolongmu... sekali saja.[/dim]",
        judul="THE JOURNEY BEGINS",
        warna="gold1",
    )

    while True:
        if village_menu(player) == "quit":
            result = "Abandoned"
            break

        outcome = run_expedition(player)
        if outcome == "victory":
            result = "Victory"
            break
        if outcome == "dead":
            result = "Defeat"
            break
        if outcome == "quit":
            result = "Abandoned"
            break
        # 'rescued' dan 'village' -> kembali ke desa.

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
