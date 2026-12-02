from config import (
    STARTING_GOLD, STARTING_DEF, MAX_LIVES,
    ATK_PER_LEVEL, RESPAWN_HP_RATIO, RESPAWN_SP_RATIO,
)
from data import levels, classes, class_skills
from settings import get_class_stats, get_start_level
from ui import input_teks, tampilkan_panel, console, lives_text, segarkan, pilih_menu

# Bonus stat tiap naik level.
LEVEL_HP_GAIN = 15
LEVEL_SP_GAIN = 8


def pilih_class():
    """Layar pemilihan class. Return nama class."""
    def header():
        blok = []
        for nama in classes:
            c = get_class_stats(nama)
            skill_teks = []
            for skill_nama, sk in class_skills[nama].items():
                dmg = f"{sk['damage']}x{sk['hits']}" if sk["hits"] > 1 else str(sk["damage"])
                kunci = f", Lv {sk['unlock']}" if sk["unlock"] > 1 else ""
                skill_teks.append(f"  - {skill_nama}: {dmg} dmg, {sk['cost']} SP{kunci}")
            blok.append(
                f"[bold gold1]{nama}[/bold gold1] ({c['tagline']})\n"
                f"[dim]{c['description']}[/dim]\n"
                f"HP {c['hp']}  SP {c['sp']}  ATK +{c['atk']}  "
                f"Crit {int(c['crit'] * 100)}%  Dodge {int(c['dodge'] * 100)}%\n"
                + "\n".join(skill_teks)
            )
        tampilkan_panel("\n\n".join(blok), judul="PILIH CLASS", warna="gold1")

    segarkan(header=header, ulang=False)
    labels = {f"{nama} - {c['tagline']}": nama for nama, c in classes.items()}
    return labels[pilih_menu("Pilih class-mu:", list(labels))]


def validasi_nama(name):
    """Periksa nama petualang. Kalau tidak valid, raise ValueError berisi pesan kesalahan."""
    name = name.strip()
    if not name:
        raise ValueError("Nama tidak boleh kosong.")
    if len(name) < 3:
        raise ValueError("Nama minimal 3 karakter.")
    if len(name) > 18:
        raise ValueError("Nama maksimal 18 karakter.")
    if not name.replace(" ", "").isalnum():
        raise ValueError("Gunakan huruf dan angka saja (spasi diperbolehkan).")
    return name


def create_player():
    tampilkan_panel(
        "[bold]Your story begins with a name.[/bold]\n"
        "[dim]Choose a name that will be remembered.[/dim]",
        judul="CREATE YOUR HERO",
        warna="gold1",
    )
    while True:
        try:
            name = validasi_nama(input_teks("Masukkan nama petualang"))
        except ValueError as error:
            console.print(f"[red]{error}[/red]")
            continue
        break

    class_name = pilih_class()
    c = get_class_stats(class_name)

    player = {
        "name": name.title(),
        "class": class_name,
        "hp": c["hp"],
        "max_hp": c["hp"],
        "sp": c["sp"],
        "max_sp": c["sp"],
        "atk": c["atk"],
        "crit_chance": c["crit"],
        "dodge_chance": c["dodge"],
        "defense": STARTING_DEF,
        "gold": STARTING_GOLD,
        "exp": 0,
        "level": 1,
        "level_name": "Novice",
        "kills": 0,
        "boss_kills": 0,
        "events_found": 0,
        "weapon": "Wooden Weapon",
        "weapons": ["Wooden Weapon"],
        "inventory": [
            {"name": "Health Potion", "qty": 3},
            {"name": "Mana Potion", "qty": 2},
        ],
        "defeated": [],
        "adventure_stage": 0,   # jumlah stage yang sudah diselesaikan pada ekspedisi saat ini
        "lives": MAX_LIVES,
        "quests": {"active": [], "completed": []},
        "boss": None,
    }
    apply_start_level(player, get_start_level())
    console.print(f"\n[bold green]Selamat datang, {player['name']} sang {class_name}![/bold green]")
    if player["level"] > 1:
        console.print(
            f"[dim]Level awal {player['level']} ({player['level_name']}) dari menu Pengaturan.[/dim]"
        )
    return player


def apply_start_level(player, level):
    """Naikkan karakter baru ke level tertentu (bonus stat sama seperti naik level biasa)."""
    level = max(1, min(len(levels), level))
    gained = level - 1
    player["exp"] = levels[level - 1]["exp"]
    player["max_hp"] += LEVEL_HP_GAIN * gained
    player["max_sp"] += LEVEL_SP_GAIN * gained
    player["atk"] += ATK_PER_LEVEL * gained
    player["hp"], player["sp"] = player["max_hp"], player["max_sp"]
    check_level(player)


def ensure_player_fields(player):
    """Menambahkan field baru agar save lama tetap kompatibel."""
    defaults = {
        "atk": 0, "defense": 0, "exp": 0, "level": 1,
        "level_name": "Novice", "events_found": 0,
        "defeated": [], "adventure_stage": 0,
        "lives": MAX_LIVES, "boss": None,
        "class": "Warrior", "crit_chance": 0.10, "dodge_chance": 0.0,
    }
    for key, value in defaults.items():
        player.setdefault(key, value)
    player.setdefault("quests", {"active": [], "completed": []})
    if isinstance(player.get("defeated"), set):
        player["defeated"] = list(player["defeated"])
    return player


def check_level(player):
    current = levels[0]
    level_number = 1
    for index, level in enumerate(levels):
        if player["exp"] >= level["exp"]:
            current = level
            level_number = index + 1
    player["level"] = level_number
    player["level_name"] = current["name"]
    return current["name"]


def add_exp(player, amount):
    old_level = player["level"]
    player["exp"] += amount
    new_name = check_level(player)
    if player["level"] > old_level:
        gained = player["level"] - old_level
        player["max_hp"] += LEVEL_HP_GAIN * gained
        player["max_sp"] += LEVEL_SP_GAIN * gained
        player["atk"] += ATK_PER_LEVEL * gained
        player["hp"] = min(player["max_hp"], player["hp"] + LEVEL_HP_GAIN * gained)
        player["sp"] = min(player["max_sp"], player["sp"] + LEVEL_SP_GAIN * gained)
        console.print(
            f"[bold gold1]LEVEL UP![/bold gold1] "
            f"{new_name} — HP/SP maksimum dan ATK meningkat."
        )


def lose_life(player):
    """Dipanggil saat kalah. Return True jika masih hidup (diselamatkan), False jika mati."""
    player["lives"] -= 1
    player["adventure_stage"] = 0
    if player["lives"] <= 0:
        player["hp"] = 0
        return False
    player["hp"] = max(1, int(player["max_hp"] * RESPAWN_HP_RATIO))
    player["sp"] = int(player["max_sp"] * RESPAWN_SP_RATIO)
    return True


def show_status(player):
    check_level(player)
    done = len(player["quests"]["completed"])
    active = len(player["quests"]["active"])
    tampilkan_panel(
        f"[bold]{player['name']}[/bold]  •  {player['class']}  •  Level {player['level']} ({player['level_name']})\n"
        f"Nyawa: {lives_text(player)}\n"
        f"EXP: {player['exp']}\n"
        f"HP: [green]{player['hp']} / {player['max_hp']}[/green]\n"
        f"SP: [cyan]{player['sp']} / {player['max_sp']}[/cyan]\n"
        f"ATK bonus: {player['atk']}  •  DEF: {player['defense']}  •  "
        f"Crit: {int(player['crit_chance'] * 100)}%  •  Dodge: {int(player['dodge_chance'] * 100)}%\n"
        f"Weapon: {player['weapon']}\n"
        f"Gold: [yellow]{player['gold']}[/yellow]\n"
        f"Enemies defeated: {player['kills']}  •  Bosses: {player['boss_kills']}\n"
        f"Events discovered: {player['events_found']}\n"
        f"Misi: {active} aktif  •  {done} selesai",
        judul="PLAYER STATUS",
        warna="cyan",
    )
