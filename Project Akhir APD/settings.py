"""Pengaturan game yang bisa diubah lewat menu (berguna untuk testing).

Disimpan di data/settings.json. Isinya:
- stages      : jumlah stage ekspedisi (MIN_STAGES..MAX_STAGES)
- start_level : level awal karakter baru
- class_stats : override stat per class, mis. {"Mage": {"hp": 500}}
"""
import json
from copy import deepcopy
from pathlib import Path

from config import ADVENTURE_STAGES, MIN_STAGES, MAX_STAGES, CAMP_STAGE, STAGE_TIER_WEIGHTS
from data import classes, levels
from ui import (
    pilih_menu, input_teks, console, tampilkan_panel, segarkan, konfirmasi,
    mode_input, pilih_mode_input, MODE_ARROW,
)

PROJECT_DIR = Path(__file__).resolve().parent
FILE_SETTINGS = PROJECT_DIR / "data" / "settings.json"

# field stat -> (label, minimal, maksimal, tampil sebagai persen?)
STAT_FIELDS = {
    "hp": ("HP", 1, 9999, False),
    "sp": ("SP", 0, 9999, False),
    "atk": ("ATK", 0, 999, False),
    "crit": ("Crit", 0, 100, True),
    "dodge": ("Dodge", 0, 100, True),
}

_cache = None


def _default_settings():
    return {"stages": ADVENTURE_STAGES, "start_level": 1, "class_stats": {}}


def _clean(raw):
    """Rapikan isi file supaya nilai rusak/di luar batas tidak merusak game."""
    result = _default_settings()
    if not isinstance(raw, dict):
        return result
    stages = raw.get("stages")
    if isinstance(stages, int) and MIN_STAGES <= stages <= MAX_STAGES:
        result["stages"] = stages
    level = raw.get("start_level")
    if isinstance(level, int) and 1 <= level <= len(levels):
        result["start_level"] = level
    overrides = raw.get("class_stats")
    if isinstance(overrides, dict):
        for class_name, stats in overrides.items():
            if class_name not in classes or not isinstance(stats, dict):
                continue
            for field, value in stats.items():
                if field not in STAT_FIELDS or isinstance(value, bool):
                    continue
                if not isinstance(value, (int, float)):
                    continue
                _, low, high, persen = STAT_FIELDS[field]
                value = float(value) if persen else int(value)
                low, high = (low / 100, high / 100) if persen else (low, high)
                if low <= value <= high:
                    result["class_stats"].setdefault(class_name, {})[field] = value
    return result


def load_settings():
    global _cache
    if _cache is None:
        try:
            with FILE_SETTINGS.open("r", encoding="utf-8") as file:
                _cache = _clean(json.load(file))
        except (OSError, json.JSONDecodeError):
            _cache = _default_settings()
    return _cache


def save_settings():
    try:
        FILE_SETTINGS.parent.mkdir(parents=True, exist_ok=True)
        with FILE_SETTINGS.open("w", encoding="utf-8") as file:
            json.dump(load_settings(), file, indent=4, ensure_ascii=False)
    except OSError as error:
        console.print(f"[red]Gagal menyimpan pengaturan: {error}[/red]")


# ---------------------------------------------------------------- getter / setter

def get_stage_count():
    return load_settings()["stages"]


def set_stage_count(value):
    load_settings()["stages"] = max(MIN_STAGES, min(MAX_STAGES, int(value)))
    save_settings()


def get_start_level():
    return load_settings()["start_level"]


def set_start_level(value):
    load_settings()["start_level"] = max(1, min(len(levels), int(value)))
    save_settings()


def get_class_stats(class_name):
    """Stat class (data.py) yang sudah ditimpa override dari Pengaturan."""
    stats = deepcopy(classes[class_name])
    stats.update(load_settings()["class_stats"].get(class_name, {}))
    return stats


def set_class_stat(class_name, field, value):
    load_settings()["class_stats"].setdefault(class_name, {})[field] = value
    save_settings()


def reset_class_stats(class_name=None):
    overrides = load_settings()["class_stats"]
    if class_name is None:
        overrides.clear()
    else:
        overrides.pop(class_name, None)
    save_settings()


def reset_all():
    global _cache
    _cache = _default_settings()
    save_settings()


def is_custom():
    """True kalau ada pengaturan yang berbeda dari default (mode testing)."""
    return load_settings() != _default_settings()


# ---------------------------------------------------------------- aturan stage

def mid_camp_stage():
    """Stage Camp tengah jalan (bisa pulang ke desa), atau None kalau stage-nya tidak ada."""
    return CAMP_STAGE if CAMP_STAGE <= get_stage_count() else None


def tier_weights_for(stage):
    """Bobot tier musuh untuk sebuah stage. Tabel di config dibuat untuk MAX_STAGES stage;
    kalau jumlah stage diubah, stage dipetakan proporsional supaya kurva kesulitan tetap sama."""
    total = get_stage_count()
    stage = max(1, min(stage, total))
    top = max(STAGE_TIER_WEIGHTS)
    if total == top:
        return STAGE_TIER_WEIGHTS[stage]
    # Stage pertama selalu setara stage 1 tabel, stage terakhir setara stage terakhir tabel.
    mapped = 1 if total == 1 else 1 + int((stage - 1) * (top - 1) / (total - 1) + 0.5)
    return STAGE_TIER_WEIGHTS[min(top, mapped)]


# ---------------------------------------------------------------- menu

def _tampil_nilai(field, value):
    _, _, _, persen = STAT_FIELDS[field]
    return f"{int(round(value * 100))}%" if persen else str(value)


def _minta_angka(pesan, low, high):
    """Minta bilangan bulat low..high. Kosong = batal (return None)."""
    while True:
        teks = input_teks(f"{pesan} ({low}-{high}, kosongkan untuk batal)")
        if not teks:
            return None
        try:
            value = int(teks)
        except ValueError:
            console.print("[red]Masukkan angka bulat.[/red]")
            continue
        if not low <= value <= high:
            console.print(f"[red]Harus di antara {low} dan {high}.[/red]")
            continue
        return value


def _menu_stage():
    value = _minta_angka("Jumlah stage", MIN_STAGES, MAX_STAGES)
    if value is None:
        return
    set_stage_count(value)
    console.print(f"[green]Jumlah stage diubah menjadi {value}.[/green]")
    if mid_camp_stage() is None:
        console.print(
            f"[dim]Camp tengah jalan ada di Stage {CAMP_STAGE}, jadi tidak muncul "
            f"kalau stage kurang dari {CAMP_STAGE}.[/dim]"
        )


def _menu_start_level():
    labels = {
        f"Level {index} ({level['name']}, {level['exp']} EXP)": index
        for index, level in enumerate(levels, start=1)
    }
    selected = pilih_menu("Level awal karakter baru:", list(labels) + ["Batal"])
    if selected == "Batal":
        return
    set_start_level(labels[selected])
    console.print(f"[green]Level awal diubah menjadi {labels[selected]}.[/green]")


def _menu_stat_class():
    class_name = pilih_menu("Pilih class:", list(classes) + ["Kembali"])
    if class_name == "Kembali":
        return
    ulang = False
    while True:
        def header():
            stats = get_class_stats(class_name)
            diubah = load_settings()["class_stats"].get(class_name, {})
            baris = []
            for field, (label, _, _, _) in STAT_FIELDS.items():
                tanda = " [yellow](diubah)[/yellow]" if field in diubah else ""
                baris.append(f"{label}: {_tampil_nilai(field, stats[field])}{tanda}")
            tampilkan_panel("\n".join(baris), judul=f"STAT {class_name.upper()}", warna="cyan")

        segarkan(header=header, ulang=ulang)
        ulang = True
        stats = get_class_stats(class_name)
        labels = {
            f"{label} (sekarang {_tampil_nilai(field, stats[field])})": field
            for field, (label, _, _, _) in STAT_FIELDS.items()
        }
        selected = pilih_menu(
            "Stat mana yang diubah?", list(labels) + ["Reset stat class ini", "Kembali"]
        )
        if selected == "Kembali":
            console.ambil_catatan()
            return
        if selected == "Reset stat class ini":
            reset_class_stats(class_name)
            console.print(f"[green]Stat {class_name} dikembalikan ke default.[/green]")
            continue
        field = labels[selected]
        label, low, high, persen = STAT_FIELDS[field]
        value = _minta_angka(f"{label} baru" + (" dalam %" if persen else ""), low, high)
        if value is None:
            continue
        set_class_stat(class_name, field, value / 100 if persen else value)
        console.print(f"[green]{label} {class_name} diubah menjadi {_tampil_nilai(field, value / 100 if persen else value)}.[/green]")


def _header_settings():
    overrides = load_settings()["class_stats"]
    diubah = ", ".join(overrides) if overrides else "default"
    mid = mid_camp_stage()
    camp = f"Stage {mid} (bisa pulang) dan sebelum boss" if mid else "sebelum boss saja"
    tampilkan_panel(
        f"Jumlah stage : [bold]{get_stage_count()}[/bold] (maks {MAX_STAGES})\n"
        f"Level awal   : [bold]{get_start_level()}[/bold]\n"
        f"Stat class   : [bold]{diubah}[/bold]\n"
        f"Mode input   : [bold]{'arrow' if mode_input() == MODE_ARROW else 'ketik'}[/bold]\n"
        f"Camp         : {camp}\n"
        "[dim]Run dengan pengaturan non-default ditandai (custom) di leaderboard.[/dim]",
        judul="PENGATURAN",
        warna="cyan",
    )


def _menu_mode_input():
    pilih_mode_input()
    nama = "arrow (panah + Enter)" if mode_input() == MODE_ARROW else "ketik (nomor + Enter)"
    console.print(f"[green]Mode input: {nama}.[/green]")


def settings_menu():
    ulang = False
    while True:
        segarkan(header=_header_settings, ulang=ulang)
        ulang = True
        choice = pilih_menu(
            "Pengaturan:",
            ["Jumlah Stage", "Level Awal", "Stat Class", "Mode Input", "Reset Semua ke Default", "Kembali"],
        )
        if choice == "Jumlah Stage":
            _menu_stage()
        elif choice == "Level Awal":
            _menu_start_level()
        elif choice == "Stat Class":
            _menu_stat_class()
            ulang = False
        elif choice == "Mode Input":
            _menu_mode_input()
        elif choice == "Reset Semua ke Default":
            if konfirmasi("Kembalikan semua pengaturan ke default?", default=False):
                reset_all()
                console.print("[green]Semua pengaturan dikembalikan ke default.[/green]")
        else:
            console.ambil_catatan()
            return
