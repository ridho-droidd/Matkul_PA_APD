try:
    from InquirerPy import inquirer
except ImportError:  # tanpa InquirerPy game tetap jalan lewat mode ketik
    inquirer = None
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn
from rich import box


# Mode input yang dipilih pemain saat game dimulai.
MODE_ARROW = "arrow"   # menu dengan panah atas/bawah + Enter (InquirerPy)
MODE_KETIK = "ketik"   # ketik nomor/teks + Enter (input() dan print() bawaan Python)
_mode = {"nilai": MODE_ARROW}

# Set: jawaban yang dianggap "ya" / "tidak" pada konfirmasi (pencarian di set cepat dan tanpa duplikat).
JAWABAN_YA = {"y", "ya"}
JAWABAN_TIDAK = {"n", "t", "tidak"}


def mode_input():
    return _mode["nilai"]


def set_mode_input(mode):
    """Pasang mode input. Tanpa InquirerPy, mode arrow otomatis diganti mode ketik."""
    if mode == MODE_ARROW and inquirer is None:
        mode = MODE_KETIK
    _mode["nilai"] = mode


def pilih_mode_input():
    """Tanya pemain mau input pakai panah atau ketik. Selalu memakai input() dan print()
    bawaan supaya tetap jalan walaupun InquirerPy tidak terpasang."""
    if inquirer is None:
        print("InquirerPy tidak terpasang, game memakai mode ketik (nomor + Enter).")
        set_mode_input(MODE_KETIK)
        return
    print("\nPilih cara input:")
    print("  1. Arrow  : tombol panah atas/bawah lalu Enter")
    print("  2. Ketik  : ketik nomor menu lalu Enter")
    while True:
        jawab = input("Ketik 1 atau 2 lalu Enter [1]: ").strip()
        try:
            if jawab == "":
                jawab = "1"  # Enter kosong = pilihan bawaan
            if jawab not in ("1", "2"):
                raise ValueError("Pilihan harus 1 atau 2.")
        except ValueError as error:
            print(error)
            continue
        break
    set_mode_input(MODE_ARROW if jawab == "1" else MODE_KETIK)


class GameConsole(Console):
    """Console yang bisa mencatat output satu aksi.

    Dipakai agar layar bisa dibersihkan (clear) di tiap langkah tanpa menghilangkan
    hasil aksi terakhir: catatan itu ditampilkan ulang tepat di bawah header layar baru.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._catatan = None
        # Console tanpa warna, dipakai mode ketik untuk menyusun teks yang lalu dicetak dengan print().
        self._polos = Console(color_system=None, highlight=False)

    def print(self, *objects, **kwargs):
        if self._catatan is not None:
            self._catatan.append((objects, kwargs))
        self.cetak(*objects, **kwargs)

    def cetak(self, *objects, **kwargs):
        """Tampilkan ke layar. Mode ketik: susun teks polos lalu cetak dengan print() bawaan."""
        if mode_input() == MODE_KETIK:
            with self._polos.capture() as hasil:
                self._polos.print(*objects, **kwargs)
            print(hasil.get(), end="")
        else:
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
        console.cetak(*objects, **kwargs)
    if setelah:
        setelah()
    console.mulai_catatan()


def bersihkan():
    console.ambil_catatan()
    console.clear()


def tekan_enter(pesan="Tekan Enter untuk lanjut..."):
    simpan, console._catatan = console._catatan, None
    try:
        if mode_input() == MODE_KETIK:
            input(f"\n{pesan}")
        else:
            console.input(f"\n[dim]{pesan}[/dim]")
    finally:
        console._catatan = simpan


def _pilih_ketik(pesan, pilihan):
    """Menu mode ketik: tampilkan daftar bernomor, pemain mengetik nomor lalu Enter."""
    pilihan = list(pilihan)
    print(f"\n{pesan}")
    for nomor, teks in enumerate(pilihan, start=1):
        print(f"  {nomor}. {teks}")
    while True:
        jawab = input(f"Ketik nomor (1-{len(pilihan)}) lalu Enter: ").strip()
        try:
            if not jawab:
                raise ValueError("Pilihan tidak boleh kosong.")
            try:
                nomor = int(jawab)
            except ValueError:
                raise ValueError("Ketik angka sesuai nomor menu.") from None
            if not 1 <= nomor <= len(pilihan):
                raise ValueError(f"Nomor harus antara 1 dan {len(pilihan)}.")
        except ValueError as error:
            print(error)
            continue
        return pilihan[nomor - 1]


def pilih_menu(pesan, pilihan):
    """Menu: panah atas/bawah lalu Enter (mode arrow) atau ketik nomor lalu Enter (mode ketik)."""
    if mode_input() == MODE_KETIK:
        return _pilih_ketik(pesan, pilihan)
    return inquirer.select(
        message=pesan,
        choices=pilihan,
        instruction="(Gunakan ↑/↓ lalu Enter)",
        pointer="❯",
        qmark="?",
    ).execute()


def input_teks(pesan, default=""):
    if mode_input() == MODE_KETIK:
        jawab = input(f"{pesan}: ").strip()
        return jawab or default
    return inquirer.text(
        message=pesan,
        default=default,
        qmark="?",
    ).execute().strip()


def input_jumlah(pesan, maksimal):
    """Minta jumlah (bilangan bulat 0..maksimal). Tidak boleh kosong dan harus angka.
    Input salah menampilkan pesan error lalu diminta ulang. 0 = batal."""
    while True:
        teks = input_teks(f"{pesan} (maks {maksimal}, 0 untuk batal)")
        try:
            if not teks:
                raise ValueError("Jumlah tidak boleh kosong.")
            try:
                jumlah = int(teks)
            except ValueError:
                raise ValueError("Jumlah harus berupa angka bulat.") from None
            if jumlah < 0:
                raise ValueError("Jumlah tidak boleh negatif.")
            if jumlah > maksimal:
                raise ValueError(f"Jumlah terlalu banyak, maksimal {maksimal}.")
        except ValueError as error:
            console.print(f"[red]{error}[/red]")
            continue
        return jumlah


def konfirmasi(pesan, default=True):
    if mode_input() != MODE_KETIK:
        return inquirer.confirm(message=pesan, default=default).execute()
    petunjuk = "Y/n" if default else "y/N"
    while True:
        jawab = input(f"{pesan} [{petunjuk}]: ").strip().lower()
        if not jawab:
            return default
        if jawab in JAWABAN_YA:
            return True
        if jawab in JAWABAN_TIDAK:
            return False
        print("Ketik y (ya) atau n (tidak).")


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
