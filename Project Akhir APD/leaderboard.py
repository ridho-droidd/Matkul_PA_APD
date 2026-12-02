import json
from pathlib import Path
from settings import is_custom
from player import validasi_nama
from ui import pilih_menu, input_teks, console, tampilkan_panel, segarkan, konfirmasi
from rich.table import Table
from rich import box

PROJECT_DIR = Path(__file__).resolve().parent
FILE_LEADERBOARD = PROJECT_DIR / "data" / "leaderboard.json"
LEGACY_FILE = PROJECT_DIR / "leaderboard.json"

# Tuple: pilihan pengurutan (label menu, kunci data). Isinya tetap, tidak perlu diubah saat program jalan.
OPSI_URUT = (
    ("Skor", "score"),
    ("Kill (musuh dikalahkan)", "kills"),
)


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
        "custom": is_custom(),  # True = dimainkan dengan pengaturan non-default (testing)
    })
    save_data(urutkan_data(data, "score"))


# ---------------------------------------------------------------- sorting

def urutkan_data(data, kunci="score"):
    """Urutkan dari terbesar ke terkecil berdasarkan `kunci` ('score' atau 'kills').
    Kalau nilainya sama, yang skornya lebih tinggi ada di atas."""
    return sorted(
        data,
        key=lambda item: (item.get(kunci, 0), item.get("score", 0)),
        reverse=True,
    )


def show_leaderboard(kunci="score", label="Skor"):
    data = urutkan_data(load_data(), kunci)
    if not data:
        tampilkan_panel("Belum ada petualang yang tercatat.", "LEADERBOARD", "yellow")
        return

    table = Table(title=f"HALL OF LEGENDS (urut: {label})", box=box.ROUNDED, header_style="bold gold1")
    table.add_column("#", justify="right")
    table.add_column("Adventurer")
    table.add_column("Score", justify="right")
    table.add_column("Kills", justify="right")
    table.add_column("Events", justify="right")
    table.add_column("Result")
    for rank, player in enumerate(data[:20], start=1):
        table.add_row(
            str(rank), player["name"], str(player.get("score", 0)),
            str(player.get("kills", 0)), str(player.get("events_found", 0)),
            player.get("result", "-") + (" [dim](custom)[/dim]" if player.get("custom") else ""),
        )
    console.print(table)


def menu_urut():
    """Pemain memilih urut berdasarkan skor atau kill, lalu tabel ditampilkan."""
    pilihan = {label: kunci for label, kunci in OPSI_URUT}
    selected = pilih_menu("Urutkan leaderboard berdasarkan:", list(pilihan) + ["Kembali"])
    if selected == "Kembali":
        return
    show_leaderboard(pilihan[selected], selected)


# ---------------------------------------------------------------- searching

def cari_nama(data, kata):
    """Linear search: cek tiap entri satu per satu, cocok kalau `kata` ada di dalam nama
    (tidak peduli huruf besar/kecil). Return list tuple (peringkat, entri)."""
    kata = kata.strip().lower()
    hasil = []
    for peringkat, item in enumerate(urutkan_data(data, "score"), start=1):
        if kata in item.get("name", "").lower():
            hasil.append((peringkat, item))
    return hasil


def search_player():
    data = load_data()
    if not data:
        console.print("[yellow]Leaderboard masih kosong.[/yellow]")
        return
    while True:
        kata = input_teks("Masukkan nama yang dicari")
        try:
            if not kata:
                raise ValueError("Nama yang dicari tidak boleh kosong.")
        except ValueError as error:
            console.print(f"[red]{error}[/red]")
            continue
        break

    hasil = cari_nama(data, kata)
    if not hasil:
        console.print(f"[yellow]Pemain '{kata}' tidak ditemukan.[/yellow]")
        return
    for peringkat, p in hasil:
        tampilkan_panel(
            f"Peringkat (skor): #{peringkat}\n"
            f"Score: {p.get('score', 0)}\nKills: {p.get('kills', 0)}\n"
            f"Boss kills: {p.get('boss_kills', 0)}\n"
            f"Events: {p.get('events_found', 0)}\nQuests: {p.get('quests_done', 0)}\n"
            f"Result: {p.get('result', '-')}",
            judul=p.get("name", "?"),
            warna="cyan",
        )


# ---------------------------------------------------------------- ubah data

def ubah_nama():
    """Ubah nama satu entri leaderboard (bagian 'ubah' dari tambah/ubah/hapus data)."""
    data = urutkan_data(load_data(), "score")
    if not data:
        console.print("[yellow]Leaderboard masih kosong, tidak ada yang bisa diubah.[/yellow]")
        return
    labels = {}
    for urutan, item in enumerate(data):
        label = f"#{urutan + 1} {item.get('name', '?')} - skor {item.get('score', 0)} ({item.get('result', '-')})"
        labels[label] = urutan
    selected = pilih_menu("Pilih entri yang namanya ingin diubah:", list(labels) + ["Batal"])
    if selected == "Batal":
        return
    entri = data[labels[selected]]
    while True:
        try:
            nama_baru = validasi_nama(input_teks(f"Nama baru untuk {entri.get('name', '?')}"))
        except ValueError as error:
            console.print(f"[red]{error}[/red]")
            continue
        break
    lama = entri.get("name", "?")
    entri["name"] = nama_baru.title()
    save_data(data)
    console.print(f"[green]Nama '{lama}' diubah menjadi '{entri['name']}'.[/green]")


# ---------------------------------------------------------------- hapus data

def hapus_entri():
    data = urutkan_data(load_data(), "score")
    if not data:
        console.print("[yellow]Leaderboard masih kosong, tidak ada yang bisa dihapus.[/yellow]")
        return
    labels = {}
    for urutan, item in enumerate(data):
        label = f"#{urutan + 1} {item.get('name', '?')} - skor {item.get('score', 0)} ({item.get('result', '-')})"
        labels[label] = urutan
    selected = pilih_menu("Pilih entri yang ingin dihapus:", list(labels) + ["Batal"])
    if selected == "Batal":
        return
    if konfirmasi(f"Hapus entri '{selected}'?", default=False):
        dihapus = data.pop(labels[selected])
        save_data(data)
        console.print(f"[green]Entri {dihapus.get('name', '?')} dihapus dari leaderboard.[/green]")


def hapus_semua():
    if not load_data():
        console.print("[yellow]Leaderboard sudah kosong.[/yellow]")
        return
    if konfirmasi("Hapus SEMUA data leaderboard? Ini tidak bisa dibatalkan.", default=False):
        save_data([])
        console.print("[green]Semua data leaderboard dihapus.[/green]")


def menu_hapus():
    choice = pilih_menu("Hapus data leaderboard:", ["Hapus satu entri", "Hapus semua data", "Batal"])
    if choice == "Hapus satu entri":
        hapus_entri()
    elif choice == "Hapus semua data":
        hapus_semua()


def leaderboard_menu():
    ulang = False
    while True:
        segarkan(ulang=ulang)
        ulang = True
        choice = pilih_menu(
            "Leaderboard:",
            ["Lihat Leaderboard", "Cari Pemain", "Ubah Nama Entri", "Hapus Data", "Kembali"],
        )
        if choice == "Lihat Leaderboard":
            menu_urut()
        elif choice == "Cari Pemain":
            search_player()
        elif choice == "Ubah Nama Entri":
            ubah_nama()
        elif choice == "Hapus Data":
            menu_hapus()
        else:
            break
