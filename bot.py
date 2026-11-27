import json, os, time
import discord
from discord import app_commands
from discord.ext import tasks

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "config.json")
DATA_PATH = os.path.join(BASE, "data.json")


def load_json(path, default):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, ensure_ascii=False, indent=2)
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


config = load_json(CONFIG_PATH, {"token": "ВСТАВЬ_ТОКЕН_БОТА", "owner_id": 0})
data = load_json(DATA_PATH, {
    "presets": {"пример": "Привет! Это пример текста.\\nВторая строка."},
    "auto": {}
})


def save_data():
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


if not config.get("token") or config["token"].startswith("ВСТАВЬ"):
    print("Открой config.json и вставь токен бота, потом запусти снова.")
    input("Нажми Enter...")
    raise SystemExit

OWNER_ID = int(config.get("owner_id") or 0)
NO_PINGS = discord.AllowedMentions(everyone=False, roles=False, users=True)


def fmt(text: str) -> str:
    return text.replace("\\n", "\n")


class Tree(app_commands.CommandTree):
    async def interaction_check(self, inter: discord.Interaction) -> bool:
        if OWNER_ID and inter.user.id != OWNER_ID:
            await inter.response.send_message("Это приватный бот.", ephemeral=True)
            return False
        return True


client = discord.Client(intents=discord.Intents.default())
tree = Tree(
    client,
    allowed_installs=app_commands.AppInstallationType(guild=True, user=True),
    allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
)


async def preset_ac(inter: discord.Interaction, current: str):
    return [app_commands.Choice(name=n, value=n)
            for n in data["presets"] if current.lower() in n.lower()][:25]


# ---------- отправка ----------
@tree.command(name="text", description="Отправить сохранённый текст")
@app_commands.describe(preset="Название пресета")
@app_commands.autocomplete(preset=preset_ac)
async def text_cmd(inter: discord.Interaction, preset: str):
    t = data["presets"].get(preset)
    if t is None:
        return await inter.response.send_message("Нет такого пресета.", ephemeral=True)
    await inter.response.send_message(fmt(t), allowed_mentions=NO_PINGS)


@tree.command(name="say", description="Отправить любой текст (\\n = новая строка)")
async def say_cmd(inter: discord.Interaction, text: str):
    await inter.response.send_message(fmt(text), allowed_mentions=NO_PINGS)


# ---------- пресеты ----------
preset_group = app_commands.Group(name="preset", description="Управление текстами")


@preset_group.command(name="add", description="Добавить/изменить пресет")
async def preset_add(inter: discord.Interaction, name: str, text: str):
    data["presets"][name] = text
    save_data()
    await inter.response.send_message(f"✅ Пресет **{name}** сохранён.", ephemeral=True)


@preset_group.command(name="remove", description="Удалить пресет")
@app_commands.autocomplete(name=preset_ac)
async def preset_remove(inter: discord.Interaction, name: str):
    if data["presets"].pop(name, None) is None:
        return await inter.response.send_message("Нет такого пресета.", ephemeral=True)
    save_data()
    await inter.response.send_message(f"🗑 Пресет **{name}** удалён.", ephemeral=True)


@preset_group.command(name="list", description="Список пресетов")
async def preset_list(inter: discord.Interaction):
    if not data["presets"]:
        return await inter.response.send_message("Пресетов нет.", ephemeral=True)
    lines = [f"**{n}** — {fmt(t)[:80]}" for n, t in data["presets"].items()]
    await inter.response.send_message("\n".join(lines)[:1900], ephemeral=True)


# ---------- автоотправка (только где бот добавлен на сервер) ----------
auto_group = app_commands.Group(name="auto", description="Автоотправка в этот канал")


@auto_group.command(name="on", description="Включить автоотправку в этом канале")
@app_commands.describe(preset="Какой текст слать", hours="Как часто (в часах)")
@app_commands.autocomplete(preset=preset_ac)
async def auto_on(inter: discord.Interaction, preset: str,
                  hours: app_commands.Range[float, 0.25, 168.0] = 3.0):
    if preset not in data["presets"]:
        return await inter.response.send_message("Нет такого пресета.", ephemeral=True)
    ch = client.get_channel(inter.channel_id) if inter.guild_id else None
    if ch is None:
        return await inter.response.send_message(
            "❌ Автоотправка работает только на серверах, куда бот добавлен (Guild Install). "
            "Здесь доступны только /text и /say.", ephemeral=True)
    data["auto"][str(inter.channel_id)] = {"preset": preset, "hours": hours, "next": time.time()}
    save_data()
    await inter.response.send_message(
        f"✅ Каждые {hours:g} ч. буду слать **{preset}** в этот канал.", ephemeral=True)


@auto_group.command(name="off", description="Выключить автоотправку в этом канале")
async def auto_off(inter: discord.Interaction):
    if data["auto"].pop(str(inter.channel_id), None) is None:
        return await inter.response.send_message("Тут автоотправка не включена.", ephemeral=True)
    save_data()
    await inter.response.send_message("⏹ Выключено.", ephemeral=True)


@auto_group.command(name="list", description="Где включена автоотправка")
async def auto_list(inter: discord.Interaction):
    if not data["auto"]:
        return await inter.response.send_message("Нигде.", ephemeral=True)
    lines = []
    for cid, j in data["auto"].items():
        left = max(0, int((j["next"] - time.time()) / 60))
        lines.append(f"<#{cid}> — **{j['preset']}**, каждые {j['hours']:g} ч., след. через {left} мин.")
    await inter.response.send_message("\n".join(lines)[:1900], ephemeral=True)


tree.add_command(preset_group)
tree.add_command(auto_group)


@tasks.loop(seconds=30)
async def scheduler():
    now, changed = time.time(), False
    for cid, job in list(data["auto"].items()):
        if now < job["next"]:
            continue
        job["next"] = now + job["hours"] * 3600
        changed = True
        ch = client.get_channel(int(cid))
        text = data["presets"].get(job["preset"])
        if ch is None or text is None:
            print(f"[auto] пропуск {cid}: нет канала или пресета")
            continue
        try:
            await ch.send(fmt(text), allowed_mentions=NO_PINGS)
            print(f"[auto] отправлено в #{ch} ({job['preset']})")
        except discord.HTTPException as e:
            print(f"[auto] ошибка в {cid}: {e}")
    if changed:
        save_data()


synced = False


@client.event
async def on_ready():
    global synced
    if not synced:
        cmds = await tree.sync()
        synced = True
        print(f"Синхронизировано команд: {len(cmds)}")
    if not scheduler.is_running():
        scheduler.start()
    print(f"Бот запущен как {client.user}")


client.run(config["token"])
