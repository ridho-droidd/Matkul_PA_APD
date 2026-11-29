from InquirerPy import inquirer
from InquirerPy.separator import Separator
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn
from rich import box


class GameConsole(Console):
    """Console yang bisa mencatat output satu aksi.

    Dipakai agar layar bisa dibersihkan (clear) di tiap langkah tanpa menghilangkan
    hasil aksi terakhir: catatan itu ditampilkan ulang tepat di bawah header layar baru.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._catatan = None

    def print(self, *objects, **kwargs):
        if self._catatan is not None:
            self._catatan.append((objects, kwargs))
        super().print(*objects, **kwargs)

    def mulai_catatan(self):
        self._catatan = []

    def ambil_catatan(self):
        sisa = self._catatan or []
        self._catatan = None
        return sisa


console = GameConsole()


def segarkan(header=None, ulang=True, setelah=None, bersih=True):
    """Bangun layar baru yang rapi.

    header : fungsi yang menggambar judul/panel layar.
    ulang  : tampilkan ulang output aksi sebelumnya (hasil serangan, pembelian, dsb.).
    setelah: fungsi yang menggambar bagian dinamis (mis. tabel status) setelah catatan.
    bersih : False = jangan clear (dipakai saat layar sebelumnya masih relevan).
    """
    sisa = console.ambil_catatan()
    if not ulang:
        sisa = []
    if bersih:
        console.clear()
    if header:
        header()
    for objects, kwargs in sisa:
        Console.print(console, *objects, **kwargs)
    if setelah:
        setelah()
    console.mulai_catatan()


def bersihkan():
    console.ambil_catatan()
    console.clear()


def tekan_enter(pesan="Tekan Enter untuk lanjut..."):
    simpan, console._catatan = console._catatan, None
    try:
        console.input(f"\n[dim]{pesan}[/dim]")
    finally:
        console._catatan = simpan


def pilih_menu(pesan, pilihan):
    """Menu keyboard: panah atas/bawah lalu Enter."""
    return inquirer.select(
        message=pesan,
        choices=pilihan,
        instruction="(Gunakan ↑/↓ lalu Enter)",
        pointer="❯",
        qmark="?",
    ).execute()


def input_teks(pesan, default=""):
    return inquirer.text(
        message=pesan,
        default=default,
        qmark="?",
    ).execute().strip()


def konfirmasi(pesan, default=True):
    return inquirer.confirm(message=pesan, default=default).execute()


def tampilkan_panel(teks, judul=None, warna="cyan"):
    console.print(Panel(teks, title=judul, border_style=warna, box=box.ROUNDED))


def tampilkan_judul():
    bersihkan()
    tampilkan_panel(
        "[bold gold1]An Average Adventure[/bold gold1]\n"
        "[dim]Every adventure leaves a legacy.[/dim]\n"
        "[italic cyan]A world of roads, ruins, and untold stories.[/italic cyan]",
        judul="ENDFIELD GROUP PROJECT  •  0.3",
        warna="gold1",
    )


def lives_text(player):
    """Representasi nyawa, misal ♥ ♥ atau ♥ ♡."""
    from config import MAX_LIVES
    lives = player.get("lives", MAX_LIVES)
    return " ".join(["[red]♥[/red]"] * lives + ["[dim]♡[/dim]"] * (MAX_LIVES - lives))


def tampilkan_status_ringkas(player, enemy=None, state=None):
    table = Table(box=box.SIMPLE, expand=True)
    table.add_column("Character", style="bold")
    table.add_column("HP")
    table.add_column("SP")
    table.add_column("Level")
    table.add_column("Lives")
    table.add_column("Gold", justify="right")
    table.add_row(
        f'{player["name"]} [dim]({player.get("class", "?")})[/dim]',
        f'{player["hp"]}/{player["max_hp"]}',
        f'{player["sp"]}/{player["max_sp"]}',
        str(player["level"]),
        lives_text(player),
        str(player["gold"]),
    )
    console.print(table)
    if enemy:
        extra = ""
        if state and state.get("poison_turns", 0) > 0:
            extra += f"  [green](Kamu terkena {state['poison_label']}: {state['poison_turns']} giliran)[/green]"
        if state and state.get("charging"):
            extra += "  [bold yellow](Sedang bersiap menyerang berat!)[/bold yellow]"
        console.print(
            f'[bold red]{enemy["name"]}[/bold red]  '
            f'HP: [red]{enemy["current_hp"]}/{enemy["hp"]}[/red]{extra}'
        )


def tampilkan_bilah(label, current, maximum, warna):
    maximum = max(1, maximum)
    current = max(0, min(current, maximum))
    with Progress(
        TextColumn(f"[bold]{label}"),
        BarColumn(bar_width=24, complete_style=warna),
        TextColumn("{task.percentage:>3.0f}%"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task(label, total=maximum, completed=current)
        progress.refresh()
