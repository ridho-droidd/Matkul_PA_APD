import json
from pathlib import Path
from ui import pilih_menu, input_teks, console, tampilkan_panel, segarkan
from rich.table import Table
from rich import box

PROJECT_DIR = Path(__file__).resolve().parent
FILE_LEADERBOARD = PROJECT_DIR / "data" / "leaderboard.json"
LEGACY_FILE = PROJECT_DIR / "leaderboard.json"


def load_data():
    FILE_LEADERBOARD.parent.mkdir(parents=True, exist_ok=True)
    source = FILE_LEADERBOARD if FILE_LEADERBOARD.exists() else LEGACY_FILE
    if not source.exists():
        return []
    try:
        with source.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        console.print("[red]Gagal membaca leaderboard; data dianggap kosong.[/red]")
        return []


def save_data(data):
    FILE_LEADERBOARD.parent.mkdir(parents=True, exist_ok=True)
    try:
        with FILE_LEADERBOARD.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except OSError as error:
        console.print(f"[red]Gagal menyimpan leaderboard: {error}[/red]")


def hitung_skor(player, result):
    return (
        player.get("kills", 0) * 100
        + player.get("boss_kills", 0) * 500
        + player.get("gold", 0)
        + player.get("events_found", 0) * 25
        + len(player.get("quests", {}).get("completed", [])) * 75
        + player.get("exp", 0)
        + (1000 if result == "Victory" else 0)
    )


def add_leaderboard(player, result):
    data = load_data()
    data.append({
        "name": player["name"],
        "kills": player.get("kills", 0),
        "boss_kills": player.get("boss_kills", 0),
        "events_found": player.get("events_found", 0),
        "quests_done": len(player.get("quests", {}).get("completed", [])),
        "gold": player.get("gold", 0),
        "exp": player.get("exp", 0),
        "score": hitung_skor(player, result),
        "result": result,
    })
    data.sort(key=lambda item: item.get("score", 0), reverse=True)
    save_data(data)


def show_leaderboard():
    data = sorted(load_data(), key=lambda item: item.get("score", 0), reverse=True)
    if not data:
        tampilkan_panel("Belum ada petualang yang tercatat.", "LEADERBOARD", "yellow")
        return

    table = Table(title="HALL OF LEGENDS", box=box.ROUNDED, header_style="bold gold1")
    table.add_column("#", justify="right")
    table.add_column("Adventurer")
    table.add_column("Score", justify="right")
    table.add_column("Kills", justify="right")
    table.add_column("Events", justify="right")
    table.add_column("Result")
    for rank, player in enumerate(data[:20], start=1):
        table.add_row(
            str(rank), player["name"], str(player["score"]),
            str(player["kills"]), str(player.get("events_found", 0)),
            player["result"],
        )
    console.print(table)


def search_player():
    data = load_data()
    if not data:
        console.print("[yellow]Leaderboard masih kosong.[/yellow]")
        return
    name = input_teks("Masukkan nama yang dicari").lower()
    if not name:
        console.print("[yellow]Pencarian tidak boleh kosong.[/yellow]")
        return
    matches = [p for p in data if name in p["name"].lower()]
    if not matches:
        console.print("[yellow]Pemain tidak ditemukan.[/yellow]")
        return
    for p in matches:
        tampilkan_panel(
            f"Score: {p['score']}\nKills: {p['kills']}\nBoss kills: {p['boss_kills']}\n"
            f"Events: {p.get('events_found', 0)}\nQuests: {p.get('quests_done', 0)}\nResult: {p['result']}",
            judul=p["name"],
            warna="cyan",
        )


def leaderboard_menu():
    ulang = False
    while True:
        segarkan(ulang=ulang)
        ulang = True
        choice = pilih_menu(
            "Leaderboard:",
            ["Lihat Leaderboard", "Cari Pemain", "Kembali"],
        )
        if choice == "Lihat Leaderboard":
            show_leaderboard()
        elif choice == "Cari Pemain":
            search_player()
        else:
            break
