from config import MAX_ACTIVE_QUESTS
from data import quests, quests_by_id
from inventori import add_item
from ui import pilih_menu, console, tampilkan_panel, segarkan


def _entry(player, quest_id):
    for entry in player["quests"]["active"]:
        if entry["id"] == quest_id:
            return entry
    return None


def is_complete(entry):
    return entry["progress"] >= quests_by_id[entry["id"]]["need"]


def update_quests(player, enemy_name):
    """Dipanggil setelah musuh dikalahkan; menambah progres misi yang relevan."""
    for entry in player["quests"]["active"]:
        quest = quests_by_id[entry["id"]]
        if quest["target"] not in ("*", enemy_name):
            continue
        if is_complete(entry):
            continue
        entry["progress"] += 1
        console.print(
            f"[bold cyan]Misi '{quest['title']}': {entry['progress']}/{quest['need']}[/bold cyan]"
        )
        if is_complete(entry):
            console.print("[bold gold1]Misi selesai! Serahkan di Papan Misi desa.[/bold gold1]")


def _reward_text(quest):
    parts = [f"{quest['gold']} Gold", f"{quest['exp']} EXP"]
    if quest["item"]:
        parts.append(f"{quest['item'][1]}x {quest['item'][0]}")
    return ", ".join(parts)


def _turn_in(player, entry):
    from player import add_exp
    quest = quests_by_id[entry["id"]]
    player["quests"]["active"].remove(entry)
    player["quests"]["completed"].append(quest["id"])
    player["gold"] += quest["gold"]
    if quest["item"]:
        add_item(player, quest["item"][0], quest["item"][1])
    tampilkan_panel(
        f"[bold green]Misi '{quest['title']}' selesai![/bold green]\n"
        f"Hadiah: {_reward_text(quest)}",
        judul="MISI SELESAI",
        warna="green",
    )
    add_exp(player, quest["exp"])


def _header_board(player):
    active = player["quests"]["active"]
    completed = player["quests"]["completed"]
    lines = []
    if active:
        lines.append("[bold]MISI AKTIF[/bold]")
        for entry in active:
            quest = quests_by_id[entry["id"]]
            status = "[green]SELESAI[/green]" if is_complete(entry) else f"{entry['progress']}/{quest['need']}"
            lines.append(f"• {quest['title']} — {status}\n  [dim]{quest['description']}[/dim]")
    else:
        lines.append("[dim]Kamu belum mengambil misi apa pun.[/dim]")
    lines.append(f"\n[dim]Slot misi: {len(active)}/{MAX_ACTIVE_QUESTS}  •  Selesai: {len(completed)}[/dim]")
    tampilkan_panel("\n".join(lines), judul="PAPAN MISI DESA", warna="yellow")


def quest_board(player):
    ulang = False
    while True:
        segarkan(header=lambda: _header_board(player), ulang=ulang)
        ulang = True

        active = player["quests"]["active"]
        completed = player["quests"]["completed"]
        available = [
            q for q in quests
            if q["id"] not in completed and _entry(player, q["id"]) is None
        ]

        choices, actions = [], {}
        for entry in active:
            if is_complete(entry):
                quest = quests_by_id[entry["id"]]
                label = f"Serahkan: {quest['title']} ({_reward_text(quest)})"
                choices.append(label)
                actions[label] = ("turn_in", entry)
        if len(active) < MAX_ACTIVE_QUESTS:
            for quest in available:
                label = f"Ambil: {quest['title']} — {quest['description']} [{_reward_text(quest)}]"
                choices.append(label)
                actions[label] = ("accept", quest)
        choices.append("Kembali")

        selected = pilih_menu("Pilih tindakan:", choices)
        if selected == "Kembali":
            console.ambil_catatan()
            return
        kind, target = actions[selected]
        if kind == "turn_in":
            _turn_in(player, target)
        else:
            player["quests"]["active"].append({"id": target["id"], "progress": 0})
            console.print(f"[cyan]Misi '{target['title']}' diambil.[/cyan]")
