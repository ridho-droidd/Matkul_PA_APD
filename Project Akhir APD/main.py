import random
from data import bosses
from player import create_player, lose_life
from battle import battle, preparation, pick_enemy, show_inventory_menu
from leaderboard import leaderboard_menu, add_leaderboard
from events import random_event, quiet_camp
from village import village_menu, VILLAGE_NAME
from ui import (
    pilih_menu, tampilkan_judul, tampilkan_panel, console, lives_text,
    segarkan, bersihkan, tekan_enter, pilih_mode_input,
)
from settings import get_stage_count, mid_camp_stage, settings_menu
from config import ENCOUNTER_WEIGHTS, CAMP_HEAL_RATIO, MAX_LIVES


def run_random_encounter(player, stage):
    """Encounter stage: battle atau event non-combat. Stage Camp tengah jalan selalu Camp.
    Return 'won', 'event', 'defeat', atau 'village' (pulang lewat Camp)."""
    if stage == mid_camp_stage():
        player["events_found"] += 1
        if quiet_camp(player) == "village":
            return "village"
        tekan_enter()
        return "event"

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
    if result == "village":
        return "village"
    if result == "battle":
        return "won"
    if result == "defeat" or player["hp"] <= 0:
        return "defeat"
    tekan_enter()  # baca hasil event sebelum layar berganti
    return "event"


def adventure_report(player, result):
    # Set: membuang duplikat, jadi hanya tersisa jenis monster yang berbeda.
    monster_unik = sorted(set(player["defeated"]))
    tampilkan_panel(
        f"Adventurer: [bold]{player['name']}[/bold]\n"
        f"Result: [bold]{result}[/bold]\n"
        f"Nyawa tersisa: {lives_text(player)}\n"
        f"Enemies defeated: {player['kills']}\n"
        f"Jenis monster berbeda: {len(monster_unik)} ({', '.join(monster_unik) or '-'})\n"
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
    tekan_enter()  # baca dulu panel DEFEAT dari battle
    bersihkan()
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
        tekan_enter()
        return "rescued"
    tampilkan_panel(
        "Kali ini tidak ada yang lewat.\n"
        "Hutan Terlupakan menelan kisahmu, dan namamu perlahan memudar dari ingatan warga desa.",
        judul="GAME OVER",
        warna="red",
    )
    return "dead"


def camp_before_boss(player, boss):
    """Event tetap: berkemah sebelum melawan boss terakhir.
    Memulihkan 50% HP & SP maksimum. Dari sini TIDAK bisa kembali ke desa."""
    before_hp, before_sp = player["hp"], player["sp"]
    player["hp"] = min(player["max_hp"], player["hp"] + int(player["max_hp"] * CAMP_HEAL_RATIO))
    player["sp"] = min(player["max_sp"], player["sp"] + int(player["max_sp"] * CAMP_HEAL_RATIO))
    persen = int(CAMP_HEAL_RATIO * 100)
    hasil = (
        f"[bold green]Kamu beristirahat di dekat api unggun. {persen}% tenagamu pulih: "
        f"+{player['hp'] - before_hp} HP, +{player['sp'] - before_sp} SP.[/bold green]\n"
        f"HP: [green]{player['hp']}/{player['max_hp']}[/green]   "
        f"SP: [cyan]{player['sp']}/{player['max_sp']}[/cyan]"
    )

    def header():
        tampilkan_panel(
            "Di ujung jalan, sebuah api unggun tua masih menyala di antara akar pohon raksasa. "
            "Beberapa petualang sebelummu pernah beristirahat di sini.\n"
            f"[italic]{boss['camp_hint']}[/italic]\n\n"
            "[dim]Inilah tempat terakhir untuk bersiap. Setelah ini tidak ada jalan pulang.[/dim]\n\n"
            + hasil,
            judul="CAMP TERAKHIR",
            warna="green",
        )

    ulang = False
    while True:
        segarkan(header=header, ulang=ulang)
        ulang = True
        choice = pilih_menu("Siap menghadapi boss?", ["Periksa Inventory", "Hadapi Boss"])
        if choice == "Periksa Inventory":
            show_inventory_menu(player)
            ulang = False
        else:
            return


def run_expedition(player):
    """Satu ekspedisi ke hutan.
    Return 'victory', 'rescued', 'dead', 'village' (pulang lewat Camp), atau 'quit'."""
    boss = next(b for b in bosses if b["name"] == player["boss"])

    total = get_stage_count()
    start = player["adventure_stage"] + 1
    ulang = False
    for stage in range(start, total + 1):
        segarkan(
            header=lambda: tampilkan_panel(
                f"Chapter Route  •  Stage {stage}/{total}\n"
                "Perjalanan berlanjut...",
                judul="THE FORGOTTEN ROAD",
                warna="cyan",
            ),
            ulang=ulang,
        )

        outcome = run_random_encounter(player, stage)
        if outcome == "defeat" or player["hp"] <= 0:
            return handle_defeat(player)

        if outcome == "village":
            # Pulang lewat Camp: progres stage direset, ekspedisi berikutnya mulai dari Stage 1.
            player["adventure_stage"] = 0
            return "village"

        player["adventure_stage"] = stage

        # Preparation diberikan setelah battle maupun event agar ritme perjalanan tidak monoton.
        action = preparation(player)
        if action == "quit":
            return "quit"
        ulang = True  # tampilkan "Rest: +HP/+SP" di bawah judul stage berikutnya

    camp_before_boss(player, boss)

    segarkan(
        header=lambda: tampilkan_panel(
            f"{boss['intro']}\n[bold red]{boss['name']} adalah penguasa terakhir Hutan Terlupakan.[/bold red]",
            judul="FINAL ENCOUNTER",
            warna="red",
        ),
        ulang=False,
    )
    if battle(player, boss, is_boss=True):
        return "victory"
    return handle_defeat(player)


def start_adventure():
    bersihkan()
    player = create_player()
    player["boss"] = random.choice(bosses)["name"]
    result = "Defeat"
    camp = mid_camp_stage()
    info_camp = (
        f"Di dalam hutan, kamu hanya bisa pulang ke desa lewat Camp di Stage {camp} "
        "(ekspedisi berikutnya mulai lagi dari Stage 1)."
        if camp else "Ekspedisi ini terlalu pendek untuk punya Camp pulang ke desa."
    )

    tampilkan_panel(
        f"Kamu tiba di desa [bold]{VILLAGE_NAME}[/bold], pintu gerbang menuju Hutan Terlupakan.\n"
        "Warga bercerita tentang monster yang kian berani, dan sesuatu yang jauh lebih besar "
        "bersembunyi di jantung hutan.\n\n"
        "[dim]Belanja di toko, tempa senjatamu, dan ambil misi dari papan desa sebelum berangkat.\n"
        f"Kamu punya {MAX_LIVES} nyawa. Kalau tumbang di hutan, seseorang mungkin akan menolongmu... sekali saja.\n"
        f"{info_camp}[/dim]",
        judul="THE JOURNEY BEGINS",
        warna="gold1",
    )
    tekan_enter()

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
    if result != "Defeat":
        bersihkan()  # pada game over, panel GAME OVER tetap terlihat di atas laporan
    adventure_report(player, result)
    tekan_enter("Tekan Enter untuk kembali ke menu utama...")


def main():
    tampilkan_judul()
    pilih_mode_input()  # arrow + Enter atau ketik nomor + Enter
    while True:
        tampilkan_judul()
        console.print("[bold]Selamat datang, petualang.[/bold]")
        console.print("[dim]Dunia menantikan kisah yang akan kamu tinggalkan.[/dim]\n")

        choice = pilih_menu(
            "Pilih menu utama:",
            ["Mulai Petualangan Baru", "Lihat Leaderboard", "Pengaturan", "Keluar"],
        )
        if choice == "Mulai Petualangan Baru":
            start_adventure()
        elif choice == "Lihat Leaderboard":
            leaderboard_menu()
        elif choice == "Pengaturan":
            settings_menu()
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
