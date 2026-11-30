import os
import re
import math
import random
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Optional

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ChatPermissions, ReplyKeyboardMarkup, KeyboardButton, BotCommand
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.enums import ChatType, ChatMemberStatus

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("Укажите токен бота в переменной окружения BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

PREFIXES = (".", "/", "!", "сап", "Сап", "САП")

FUNCS = {
    "sqrt": math.sqrt, "abs": abs,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "log": math.log10, "log10": math.log10, "log2": math.log2,
    "ln": math.log, "exp": math.exp,
    "floor": math.floor, "ceil": math.ceil, "round": round,
    "fact": math.factorial,
}

CONSTS = {"pi": math.pi, "e": math.e}

UNICODE_MAP = {
    "×": "*", "✕": "*", "∙": "*", "⋅": "*",
    "÷": "/", "⁄": "/",
    "−": "-", "–": "-", "—": "-", "‐": "-",
    "⁻": "-", "⁺": "+",
    "π": "pi",
    "≤": "<=", "≥": ">=",
    ",": ".",
}

NATURE_FACTS = [
    "Осьминоги имеют три сердца и синюю кровь.",
    "Банан — это ягода, а клубника — нет.",
    "Акулы существуют дольше деревьев: они появились более 400 миллионов лет назад.",
    "У улиток может быть до 14 000 зубов.",
    "Медузы на 95% состоят из воды.",
    "Колибри — единственные птицы, которые умеют летать назад.",
    "Вулкан на Марсе Олимп — самый высокий в Солнечной системе (почти 22 км).",
    "У жирафа язык длиной около 50 см и синего цвета.",
    "Пчёлы распознают человеческие лица.",
    "Самое быстрое животное на Земле — гепард, он разгоняется до 120 км/ч.",
    "Дельфины спят с одним открытым глазом.",
    "У коал отпечатки пальцев почти идентичны человеческим.",
    "Слон — единственное животное, которое не умеет прыгать.",
    "Самое громкое животное — синий кит, его крик слышен на расстоянии 800 км.",
    "Лягушки пьют воду через кожу.",
    "У хамелеонов глаза двигаются независимо друг от друга.",
    "Морские звёзды не имеют мозга.",
    "Пингвины могут прыгать в высоту до 2 метров.",
    "У жирафов самое высокое кровяное давление среди животных.",
    "Самое маленькое птичье яйцо у колибри — размером с горошину.",
    "Крокодилы не умеют высовывать язык.",
    "У муравьёв нет лёгких, они дышат через специальные отверстия.",
    "Самое тяжёлое насекомое — голиаф-жук, весит до 100 г.",
    "У акул нет костей, только хрящи.",
    "Бамбук может вырасти на 91 см за один день.",
    "У осьминога девять мозгов: один центральный и по одному в каждом щупальце.",
    "Самая ядовитая змея — тайпан, её яд может убить 100 человек.",
    "У кошек есть уникальный орган — якобсонов орган, для улавливания запахов.",
    "Слоны умеют распознавать себя в зеркале.",
    "Самое долгоживущее животное — гренландская акула, живёт более 400 лет.",
    "У утконоса ядовитые шпоры на задних лапах.",
    "Пчёлы делают мёд, пережёвывая нектар и добавляя ферменты.",
    "Самый большой организм на Земле — грибница опята в Орегоне, площадью 965 гектаров.",
    "У китов нет зубов в привычном смысле, у усатых китов есть пластины из кератина.",
    "Гепарды не умеют рычать, они мурлыкают и пищат.",
    "Самое холодное место на Земле — станция Восток в Антарктиде, −89,2°C.",
    "У лягушек зубы есть только на верхней челюсти.",
    "Морские коньки — единственные рыбы, у которых беременность носит самец.",
    "Самый высокий водопад — Анхель в Венесуэле, 979 метров.",
    "У белых медведей кожа чёрная, а шерсть прозрачная.",
    "Деревья общаются друг с другом через грибные сети под землёй.",
    "Самое быстрое насекомое — стрекоза, скорость до 90 км/ч.",
    "У кроликов зубы растут всю жизнь.",
    "Киты поют песни, которые длятся до 30 минут.",
    "Самое глубокое место в океане — Марианская впадина, почти 11 км.",
    "У летучих мышей ультразвуковая эхолокация.",
    "Кактусы могут жить без воды месяцами.",
    "Самое тяжёлое дерево — баобаб, вес до 100 тонн.",
    "У оленей рога сбрасываются каждый год.",
    "Пингвины живут только в Южном полушарии.",
]

def normalize(src: str) -> str:
    for k, v in UNICODE_MAP.items():
        src = src.replace(k, v)
    src = re.sub(r"(?<=\d)\s*[xх]\s*(?=\d)", "*", src)
    return src

def tokenize(src: str):
    src = normalize(src)
    tokens = []
    i = 0
    while i < len(src):
        c = src[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit() or (c == "." and i + 1 < len(src) and src[i + 1].isdigit()):
            num = ""
            while i < len(src) and (src[i].isdigit() or src[i] == "."):
                num += src[i]
                i += 1
            if num.count(".") > 1:
                raise ValueError(f"Некорректное число: {num}")
            try:
                tokens.append(("num", float(num)))
            except ValueError:
                raise ValueError(f"Некорректное число: {num}")
            continue
        if c.isalpha():
            word = ""
            while i < len(src) and (src[i].isalpha() or src[i].isdigit()):
                word += src[i]
                i += 1
            word = word.lower()
            if word in CONSTS:
                tokens.append(("const", word))
            else:
                tokens.append(("func", word))
            continue
        if c == "√":
            tokens.append(("sqrt", "√"))
            i += 1
            continue
        if c == "%":
            prev = src[:i].rstrip()
            postfix = bool(prev) and (prev[-1].isdigit() or prev[-1] == ")" or prev[-1] == ".")
            tokens.append(("%p" if postfix else "%", "%"))
            i += 1
            continue
        if c == "!":
            tokens.append(("!", "!"))
            i += 1
            continue
        if c in "+-*/^()":
            tokens.append((c, c))
            i += 1
            continue
        raise ValueError(f"Недопустимый символ: {c}")
    return tokens

def evaluate(expression: str):
    tokens = tokenize(expression)
    state = [0]

    def peek():
        return tokens[state[0]] if state[0] < len(tokens) else None

    def eat(kind):
        if state[0] >= len(tokens) or tokens[state[0]][0] != kind:
            raise ValueError(f"ожидалось {kind}")
        tok = tokens[state[0]]
        state[0] += 1
        return tok

    def parse_expr():
        left = parse_term()
        while peek() and peek()[0] in "+-":
            op = tokens[state[0]][0]
            state[0] += 1
            right = parse_term()
            left = left + right if op == "+" else left - right
        return left

    def parse_term():
        left = parse_power()
        while peek() and peek()[0] in "*/%":
            op = tokens[state[0]][0]
            state[0] += 1
            right = parse_power()
            if op == "*":
                left = left * right
            elif op == "/":
                if right == 0:
                    raise ValueError("деление на ноль")
                left = left / right
            else:
                if right == 0:
                    raise ValueError("деление на ноль")
                left = left % right
        return left

    def parse_power():
        base = parse_unary()
        if peek() and peek()[0] == "^":
            state[0] += 1
            return base ** parse_power()
        return base

    def parse_unary():
        if peek() and peek()[0] in "+-":
            op = tokens[state[0]][0]
            state[0] += 1
            value = parse_unary()
            return -value if op == "-" else value
        if peek() and peek()[0] == "sqrt":
            state[0] += 1
            return math.sqrt(parse_unary())
        return parse_atom()

    def parse_atom():
        tok = peek()
        if tok is None:
            raise ValueError("незавершённое выражение")
        if tok[0] == "num":
            state[0] += 1
            value = tok[1]
        elif tok[0] == "const":
            state[0] += 1
            value = CONSTS[tok[1]]
            if peek() and peek()[0] == "(":
                state[0] += 1
                arg = parse_expr()
                eat(")")
                value = value * arg
        elif tok[0] == "(":
            state[0] += 1
            value = parse_expr()
            eat(")")
        elif tok[0] == "func":
            state[0] += 1
            fn = FUNCS.get(tok[1])
            if fn is None:
                raise ValueError(f"нет функции {tok[1]}")
            eat("(")
            arg = parse_expr()
            eat(")")
            value = fn(arg)
        else:
            raise ValueError("лишние символы")
        while peek() and peek()[0] == "%p":
            state[0] += 1
            value = value / 100.0
        while peek() and peek()[0] == "!":
            state[0] += 1
            if abs(value - round(value)) > 1e-9 or value < 0:
                raise ValueError("факториал только для целого неотрицательного числа")
            value = math.factorial(int(round(value)))
        return value

    result = parse_expr()
    if state[0] != len(tokens):
        raise ValueError("лишние символы в конце")
    return result

def format_number(value) -> str:
    if not math.isfinite(value):
        return "не число"
    if float(value).is_integer() and abs(value) < 1e15:
        return str(int(value))
    return str(float(f"{value:.12g}"))

def strip_prefix(text: str) -> str:
    lowered = text.lower().strip()
    for p in PREFIXES:
        if lowered.startswith(p.lower()):
            return text[len(p):].strip()
    return text.strip()

def is_admin(member) -> bool:
    return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR)

async def check_admin(message: Message) -> bool:
    if message.chat.type == ChatType.PRIVATE:
        return True
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    return is_admin(member)

def parse_time(text: str) -> Optional[timedelta]:
    text = text.lower().strip()
    patterns = [
        (r"(\d+)\s*(?:д|день|дня|дней|day|days)", "days"),
        (r"(\d+)\s*(?:ч|час|часа|часов|h|hour|hours)", "hours"),
        (r"(\d+)\s*(?:м|мин|минута|минуты|минут|m|min|minute|minutes)", "minutes"),
        (r"(\d+)\s*(?:с|сек|секунда|секунды|секунд|s|sec|second|seconds)", "seconds"),
    ]
    total = timedelta()
    found = False
    for pattern, unit in patterns:
        match = re.search(pattern, text)
        if match:
            found = True
            value = int(match.group(1))
            if unit == "days":
                total += timedelta(days=value)
            elif unit == "hours":
                total += timedelta(hours=value)
            elif unit == "minutes":
                total += timedelta(minutes=value)
            elif unit == "seconds":
                total += timedelta(seconds=value)
    return total if found else None

def extract_user_id(message: Message) -> Optional[int]:
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    text = message.text or ""
    mention = re.search(r"@(\w+)", text)
    if mention:
        return None
    numbers = re.findall(r"\b(\d{5,})\b", text)
    if numbers:
        return int(numbers[0])
    return None

async def resolve_user(message: Message) -> Optional[int]:
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    text = message.text or ""
    entities = message.entities or []
    for ent in entities:
        if ent.type == "text_mention" and ent.user:
            return ent.user.id
        if ent.type == "mention":
            username = text[ent.offset + 1:ent.offset + ent.length]
            try:
                chat = await bot.get_chat(f"@{username}")
                return chat.id
            except Exception:
                pass
    numbers = re.findall(r"\b(\d{5,})\b", text)
    if numbers:
        return int(numbers[0])
    return None

def build_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="Команды"),
        KeyboardButton(text="Курс")
    )
    builder.row(
        KeyboardButton(text="Факт"),
        KeyboardButton(text="Праздники")
    )
    return builder.as_markup(resize_keyboard=True)

HELP_TEXT = """📋 Список команд:

/start — приветствие
/help или Команды — этот список

Реши пример — решить математический пример
Пример: Реши 2+2*2

Ид [@юзер] — получить Telegram ID (можно ответом)

Бан время [@юзер] — бан пользователя (только админы)
Пример: Бан 1 день @user

Мут время [@юзер] — мут пользователя (только админы)
Пример: Мут 30 мин

Кик [@юзер] — кик на 1 минуту (только админы)

Разбан [@юзер] — разбанить
Размут [@юзер] — размутить

Поиск запрос — поиск в Яндекс
Пример: Поиск котики

Курс — курсы валют к рублю

Рег [@юзер] — дата регистрации аккаунта (примерно)

Репорт — тегнуть админов (только ответом на сообщение)

Пин — закрепить сообщение (ответом)
Анпин — открепить сообщение (ответом)

Праздники — праздники сегодня (МСК)
Факт — случайный факт о природе

Префиксы: . / ! Сап"""

@dp.startup()
async def on_startup():
    await bot.set_my_commands([
        BotCommand(command="help", description="Команды"),
    ])

@dp.message(CommandStart())
async def cmd_start(message: Message):
    markup = build_menu() if message.chat.type == ChatType.PRIVATE else None
    await message.answer(
        "Приветствую!\n/help для полного доступа команд.",
        reply_markup=markup
    )

@dp.message(Command("help"))
@dp.message(F.text.lower() == "команды")
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT)

@dp.message(F.text.startswith("Реши") | F.text.startswith("реши") | F.text.startswith(".реши") | F.text.startswith("/реши") | F.text.startswith("!реши") | F.text.startswith("Сап реши") | F.text.startswith("сап реши"))
async def cmd_solve(message: Message):
    text = message.text or ""
    expression = None
    lowered = text.lower().strip()
    for p in PREFIXES:
        if lowered.startswith(p.lower()):
            text = text[len(p):].strip()
            lowered = text.lower()
            break
    if lowered.startswith("реши"):
        expression = text[4:].strip()
    if not expression:
        await message.answer("Пример: Реши 2 + 2 * 2")
        return
    try:
        value = evaluate(expression)
        await message.answer(f"{expression} = {format_number(value)}")
    except Exception as e:
        await message.answer(f"Не смог решить: {e}")

@dp.message(F.text.startswith("Ид") | F.text.startswith("ид") | F.text.startswith(".ид") | F.text.startswith("/ид") | F.text.startswith("!ид") | F.text.startswith("Сап ид") | F.text.startswith("сап ид"))
async def cmd_id(message: Message):
    user_id = await resolve_user(message)
    if user_id is None and message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
    if user_id is None:
        user_id = message.from_user.id
        await message.answer(f"Твой ID: `{user_id}`", parse_mode="Markdown")
    else:
        await message.answer(f"ID пользователя: `{user_id}`", parse_mode="Markdown")

@dp.message(F.text.startswith("Бан") | F.text.startswith("бан") | F.text.startswith(".бан") | F.text.startswith("/бан") | F.text.startswith("!бан") | F.text.startswith("Сап бан") | F.text.startswith("сап бан"))
async def cmd_ban(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    user_id = await resolve_user(message)
    if user_id is None:
        await message.answer("Укажи пользователя (ответом или @username / id).")
        return
    time_delta = parse_time(message.text or "")
    until_date = None
    if time_delta:
        until_date = datetime.now(timezone.utc) + time_delta
    try:
        await bot.ban_chat_member(message.chat.id, user_id, until_date=until_date)
        if time_delta:
            await message.answer(f"Пользователь забанен на {time_delta}.")
        else:
            await message.answer("Пользователь забанен навсегда.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Мут") | F.text.startswith("мут") | F.text.startswith(".мут") | F.text.startswith("/мут") | F.text.startswith("!мут") | F.text.startswith("Сап мут") | F.text.startswith("сап мут"))
async def cmd_mute(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    user_id = await resolve_user(message)
    if user_id is None:
        await message.answer("Укажи пользователя (ответом или @username / id).")
        return
    time_delta = parse_time(message.text or "")
    if not time_delta:
        time_delta = timedelta(hours=1)
    until_date = datetime.now(timezone.utc) + time_delta
    permissions = ChatPermissions(can_send_messages=False)
    try:
        await bot.restrict_chat_member(message.chat.id, user_id, permissions=permissions, until_date=until_date)
        await message.answer(f"Пользователь замучен на {time_delta}.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Кик") | F.text.startswith("кик") | F.text.startswith(".кик") | F.text.startswith("/кик") | F.text.startswith("!кик") | F.text.startswith("Сап кик") | F.text.startswith("сап кик"))
async def cmd_kick(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    user_id = await resolve_user(message)
    if user_id is None:
        await message.answer("Укажи пользователя (ответом или @username / id).")
        return
    until_date = datetime.now(timezone.utc) + timedelta(minutes=1)
    try:
        await bot.ban_chat_member(message.chat.id, user_id, until_date=until_date)
        await message.answer("Пользователь кикнут на 1 минуту.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Разбан") | F.text.startswith("разбан") | F.text.startswith(".разбан") | F.text.startswith("/разбан") | F.text.startswith("!разбан") | F.text.startswith("Сап разбан") | F.text.startswith("сап разбан"))
async def cmd_unban(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    user_id = await resolve_user(message)
    if user_id is None:
        await message.answer("Укажи пользователя.")
        return
    try:
        await bot.unban_chat_member(message.chat.id, user_id, only_if_banned=True)
        await message.answer("Пользователь разбанен.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Размут") | F.text.startswith("размут") | F.text.startswith(".размут") | F.text.startswith("/размут") | F.text.startswith("!размут") | F.text.startswith("Сап размут") | F.text.startswith("сап размут"))
async def cmd_unmute(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    user_id = await resolve_user(message)
    if user_id is None:
        await message.answer("Укажи пользователя.")
        return
    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True
    )
    try:
        await bot.restrict_chat_member(message.chat.id, user_id, permissions=permissions)
        await message.answer("Пользователь размучен.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Поиск") | F.text.startswith("поиск") | F.text.startswith(".поиск") | F.text.startswith("/поиск") | F.text.startswith("!поиск") | F.text.startswith("Сап поиск") | F.text.startswith("сап поиск"))
async def cmd_search(message: Message):
    text = message.text or ""
    query = strip_prefix(text)
    if query.lower().startswith("поиск"):
        query = query[5:].strip()
    if not query:
        await message.answer("Укажи запрос. Пример: Поиск котики")
        return
    from urllib.parse import quote
    url = f"https://yandex.ru/search/?text={quote(query)}"
    await message.answer(f"🔍 Поиск: {query}\n{url}")

@dp.message(F.text.lower().in_({"курс", ".курс", "/курс", "!курс", "сап курс", "сапкурс"}))
async def cmd_currency(message: Message):
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            rates = {}
            async with session.get("https://api.exchangerate-api.com/v4/latest/RUB") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    rates_from_rub = data.get("rates", {})
                    inv = {k: 1 / v for k, v in rates_from_rub.items() if v}
                    rates["USD"] = inv.get("USD", 0)
                    rates["EUR"] = inv.get("EUR", 0)
                    rates["CNY"] = inv.get("CNY", 0)
                    rates["GBP"] = inv.get("GBP", 0)
                    rates["BYN"] = inv.get("BYN", 0)
            async with session.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,the-open-network&vs_currencies=rub") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    rates["BTC"] = data.get("bitcoin", {}).get("rub", 0)
                    rates["ETH"] = data.get("ethereum", {}).get("rub", 0)
                    rates["TON"] = data.get("the-open-network", {}).get("rub", 0)
        text = "💱 Курсы к рублю:\n\n"
        text += f"₿ Биткоин: {rates.get('BTC', 0):,.0f} ₽\n"
        text += f"Ξ Эфиркойн: {rates.get('ETH', 0):,.0f} ₽\n"
        text += f"💎 Toncoin: {rates.get('TON', 0):,.0f} ₽\n"
        text += f"$ Доллар: {rates.get('USD', 0):.2f} ₽\n"
        text += f"€ Евро: {rates.get('EUR', 0):.2f} ₽\n"
        text += f"¥ Юань: {rates.get('CNY', 0):.2f} ₽\n"
        text += f"Br Белорусский рубль: {rates.get('BYN', 0):.2f} ₽\n"
        text += f"£ Фунт: {rates.get('GBP', 0):.2f} ₽"
        await message.answer(text)
    except Exception as e:
        await message.answer(f"Не удалось получить курсы: {e}")

@dp.message(F.text.startswith("Рег") | F.text.startswith("рег") | F.text.startswith(".рег") | F.text.startswith("/рег") | F.text.startswith("!рег") | F.text.startswith("Сап рег") | F.text.startswith("сап рег"))
async def cmd_reg(message: Message):
    user_id = await resolve_user(message)
    if user_id is None:
        user_id = message.from_user.id
    approx = 2013 + (user_id // 10**9)
    if user_id < 10**9:
        approx_year = 2010 + (user_id // 10**8)
    else:
        approx_year = 2015 + ((user_id - 10**9) // 5 * 10**8)
    await message.answer(f"Примерная дата регистрации аккаунта ID {user_id}: около {approx_year} года.\n(Точную дату Telegram не предоставляет публично)")

@dp.message(F.text.startswith("Репорт") | F.text.startswith("репорт") | F.text.startswith(".репорт") | F.text.startswith("/репорт") | F.text.startswith("!репорт") | F.text.startswith("Сап репорт") | F.text.startswith("сап репорт"))
async def cmd_report(message: Message):
    if not message.reply_to_message:
        await message.answer("Используй команду в ответ на сообщение.")
        return
    try:
        admins = await bot.get_chat_administrators(message.chat.id)
        mentions = []
        for admin in admins:
            if admin.user.is_bot:
                continue
            if admin.user.username:
                mentions.append(f"@{admin.user.username}")
            else:
                mentions.append(f'<a href="tg://user?id={admin.user.id}">{admin.user.full_name}</a>')
        if not mentions:
            await message.answer("Администраторы не найдены.")
            return
        text = "⚠️ Репорт!\n" + " ".join(mentions)
        await message.answer(text, parse_mode="HTML")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Пин") | F.text.startswith("пин") | F.text.startswith(".пин") | F.text.startswith("/пин") | F.text.startswith("!пин") | F.text.startswith("Сап пин") | F.text.startswith("сап пин"))
async def cmd_pin(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    if not message.reply_to_message:
        await message.answer("Ответь на сообщение, которое нужно закрепить.")
        return
    try:
        await bot.pin_chat_message(message.chat.id, message.reply_to_message.message_id)
        await message.answer("Сообщение закреплено.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.startswith("Анпин") | F.text.startswith("анпин") | F.text.startswith(".анпин") | F.text.startswith("/анпин") | F.text.startswith("!анпин") | F.text.startswith("Сап анпин") | F.text.startswith("сап анпин"))
async def cmd_unpin(message: Message):
    if not await check_admin(message):
        await message.answer("Только для администраторов.")
        return
    if not message.reply_to_message:
        await message.answer("Ответь на сообщение, которое нужно открепить.")
        return
    try:
        await bot.unpin_chat_message(chat_id=message.chat.id, message_id=message.reply_to_message.message_id)
        await message.answer("Сообщение откреплено.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.lower().in_({"праздники", ".праздники", "/праздники", "!праздники", "сап праздники"}))
async def cmd_holidays(message: Message):
    try:
        import aiohttp
        today = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%d")
        today_display = datetime.now(timezone(timedelta(hours=3))).strftime("%d.%m.%Y")
        async with aiohttp.ClientSession() as session:
            url = "https://date.nager.at/api/v3/NextPublicHolidaysWorldwide"
            async with session.get(url) as resp:
                if resp.status == 200:
                    holidays = await resp.json()
                    today_h = [h for h in holidays if h.get("date") == today]
                    if today_h:
                        lines = []
                        for h in today_h:
                            name = h.get("localName") or h.get("name") or "Праздник"
                            country = h.get("countryCode", "")
                            lines.append(f"• {name} ({country})")
                        text = f"🎉 Сегодня ({today_display}) праздники в мире:\n\n" + "\n".join(lines)
                        await message.answer(text)
                    else:
                        await message.answer(f"Сегодня ({today_display}) официальных праздников в мире нет (по доступным данным).")
                else:
                    await message.answer("Не удалось получить данные о праздниках.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

@dp.message(F.text.lower().in_({"факт", ".факт", "/факт", "!факт", "сап факт"}))
async def cmd_fact(message: Message):
    fact = random.choice(NATURE_FACTS)
    await message.answer(f"🌿 {fact}")

@dp.message(F.text)
async def fallback(message: Message):
    text = (message.text or "").strip().lower()
    if text in {"test", "тест", "сап", "sap"}:
        await message.answer("Test")
        return
    if any(text.startswith(p.lower()) for p in PREFIXES) or text.startswith("реши"):
        expression = None
        raw = message.text or ""
        for p in PREFIXES:
            if raw.lower().startswith(p.lower()):
                raw = raw[len(p):].strip()
                break
        if raw.lower().startswith("реши"):
            expression = raw[4:].strip()
        if expression:
            try:
                value = evaluate(expression)
                await message.answer(f"{expression} = {format_number(value)}")
            except Exception as e:
                await message.answer(f"Не смог решить: {e}")
        else:
            await message.answer("Пример: реши 2 + 2 * 2")

if __name__ == "__main__":
    dp.run_polling(bot)
