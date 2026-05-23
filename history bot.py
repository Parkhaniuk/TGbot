import random
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "8782165712:AAHCXlt36OLeJDUDcCEOKZ1KombhwU4IHlQ"

# ─── База дат (дата → событие) ───────────────────────────────────────────────
ALL_DATES = [
    # Древние цивилизации
    ("4 тыс. до н.э.", "Возникновение Шумерского государства (первого государства в мире)"),
    ("4–3 тыс. до н.э.", "Объединение номов в Верхнем Египте под властью Менеса"),
    ("8–6 век до н.э.", "Великая Греческая колонизация"),
    # Древняя Русь
    ("882", "Захват Киева Олегом (официальная дата создания Древней Руси)"),
    ("907", "Поход Олега на Царьград (подписание выгодного договора с Византией, по которому русы могли торговать без пошлин)"),
    ("941", "Неудачный поход Игоря на Византию"),
    ("945", "Смерть Игоря в столкновении с древлянами"),
    ("1097", "Съезд князей в Любече"),
    ("1132", "Официальное начало разробленности в Киеве после смерти князя Мстислава"),
    ("1185", "Неудачный поход на половцев новгород-северского князя Игоря Святославича"),
    # Средневековье
    ("476", "Падение Западной Римской империи"),
    ("751", "Таласская битва, поражение Китая от арабов"),
    ("800", "Коронация Карла Великого"),
    ("843", "Раздел империи Карла Великого между его внуками (Верденский договор)"),
    ("962", "Создание Оттоном I Священной Римской империи на основе Центральной части бывшей Франкской империи"),
    ("1054", "Раздел христианской церкви на западную (католическую) и восточную (православную)"),
    ("1096–1270", "Крестовые походы"),
    ("1137", "Создание кортесов в Кастилии (Испании)"),
    ("1198", "Создание в Иерусалиме Тевтонского ордена"),
    ("1206", "Создание в Индии арабского государства — Делийского султаната"),
    ("1212", "Победа объединённых испанских сил над маврами"),
    ("1258", "Падение Арабского халифата, завоевание монголами"),
    ("1265", "Создание Парламента в Англии"),
    ("1302", "Создание Генеральных штатов во Франции"),
    ("1439", "Флорентийская уния"),
    ("1445", "Изобретение печатного станка И. Гутенбергом"),
    ("1448", "Избрание Московским собором первого русского митрополита РПЦ — Ионы"),
    ("1453", "Падение Константинополя, захват Византии турками"),
    ("1478", "Присоединение Новгорода к Российскому государству"),
    # Новое время
    ("1517", "Начало Реформации в Европе"),
    ("1534", "Создание англиканской церкви"),
    ("1534", "Начало колонизации Америки Францией, основание колонии в Квебеке"),
    ("1545–1563", "Тридентский собор"),
    ("1566–1609", "Буржуазная революция в Нидерландах"),
    ("1572", "Варфоломеевская ночь"),
    ("1598", "Нантский эдикт"),
    ("1618–1648", "Тридцатилетняя война"),
    ("1648", "Вестфальский мир, завершивший Тридцатилетнюю войну"),
    ("1640–1660", "Революция в Англии"),
    ("1641–1853", "Самоизоляция Японии (сакоку)"),
    ("1683", "Битва за Вену"),
    ("1775–1783", "Война за независимость американских колоний"),
    ("1789–1799", "Великая Французская революция"),
    # 1801–1917
    ("1810–1826", "Война за независимость испанских колоний в Америке"),
    ("1812", "Отечественная война (Наполеон против России)"),
    ("1815", "Венский конгресс"),
    ("1815", "Создание Священного союза"),
    ("1821", "Антитурецкое восстание в Греции"),
    ("1822", "Провозглашение независимости Бразилии"),
    ("1825", "Восстание декабристов"),
    ("1830", "Июльская революция во Франции"),
    ("1830", "Начало революции в Бельгии"),
    ("1848", "Установление второй республики во Франции"),
    ("1848–1849", "Революции во Франции, Австрии, Пруссии и тд."),
    ("1870", "Объединение Италии"),
    ("1871", "Объединение Германии, создание Германской империи"),
    ("1877–1878", "Русско-турецкая война"),
    ("1880–1881, 1899–1902", "Англо-бурские войны"),
    ("1904–1905", "Русско-японская война"),
    ("1912", "Создание Сунь Ятсеном партии Гоминьдан в Китае"),
    ("1914–1918", "Первая мировая война"),
    ("21 февраля – 18 декабря 1916", "Верденская мясорубка"),
    ("11 ноября 1918", "Компьенское перемирие"),
    # 1917–1945
    ("1918", "Буржуазно-демократические революции в Венгрии и Австрии"),
    ("1918–1919", "Ноябрьская революция в Германии"),
    ("1919–1920", "Парижская (Версальская) мирная конференция"),
    ("1919", "Версальский мирный договор"),
    ("1920", "Создание Лиги Наций"),
    ("1921–1922", "Вашингтонская мирная конференция"),
    ("1922", "Приход к власти фашистов в Италии"),
    ("1922", "Провозглашение независимости Египта"),
    ("30 декабря 1922", "Создание СССР"),
    ("1923", "Провозглашение республики в Турции"),
    ("1925", "Приход к власти в Иране Резы-шаха-Пехлеви"),
    ("1929–1933", "Великая депрессия (мировой кризис)"),
    ("1931", "Вторжение Японии в Маньчжурию"),
    ("1933", "Приход к власти НСДАП в Германии (нацистов)"),
    ("1935", "Нападение Италии на Эфиопию"),
    ("1936–1939", "Гражданская война в Испании"),
    ("1937–1945", "Японо-китайская война"),
    ("1939–1945", "Вторая мировая война"),
]

# Убираем дубликаты по паре (дата+событие)
ALL_DATES = list(dict.fromkeys(ALL_DATES))

# ─── Состояния ────────────────────────────────────────────────────────────────
MENU = "MENU"
QUIZ = "QUIZ"

# ─── Хелперы ──────────────────────────────────────────────────────────────────

def get_section(date_str: str) -> str:
    """Определяем эпоху записи для подбора умных дистракторов."""
    digits = ''.join(c for c in date_str if c.isdigit())
    if not digits:
        return "ancient"
    try:
        year = int(digits[:4])
    except:
        return "ancient"
    if year < 0 or date_str.startswith("4 тыс") or date_str.startswith("8") and "век" in date_str:
        return "ancient"
    if year < 1500:
        return "medieval"
    if year < 1800:
        return "early_modern"
    if year < 1900:
        return "modern"
    return "contemporary"

def year_to_int(date_str: str) -> int:
    digits = ''.join(c for c in date_str if c.isdigit())
    if not digits:
        return -9999
    return int(digits[:4])

def smart_distractors(correct_date: str, correct_event: str, mode: str, n: int = 3) -> list:
    """Подбираем n дистракторов, близких по эпохе."""
    correct_year = year_to_int(correct_date)
    section = get_section(correct_date)

    pool = [
        (d, e) for d, e in ALL_DATES
        if (d, e) != (correct_date, correct_event)
    ]

    # Сортируем по близости года
    def proximity(item):
        y = year_to_int(item[0])
        return abs(y - correct_year)

    pool.sort(key=proximity)

    # Берём сначала ближайшие, но не одинаковые по дате
    seen_dates = {correct_date}
    seen_events = {correct_event}
    result = []

    for d, e in pool:
        if mode == "date":          # вопрос: «какая дата?» → дистракторы = другие даты
            if d not in seen_dates:
                result.append((d, e))
                seen_dates.add(d)
        else:                        # вопрос: «какое событие?» → дистракторы = другие события
            if e not in seen_events:
                result.append((d, e))
                seen_events.add(e)
        if len(result) == n:
            break

    # Если не хватило — берём любые оставшиеся
    if len(result) < n:
        for d, e in pool:
            if mode == "date":
                if d not in seen_dates:
                    result.append((d, e))
                    seen_dates.add(d)
            else:
                if e not in seen_events:
                    result.append((d, e))
                    seen_events.add(e)
            if len(result) == n:
                break

    return result[:n]


def build_question(q_item: tuple, mode: str) -> dict:
    """
    mode = 'date'  → в вопросе событие, выбираем дату
    mode = 'event' → в вопросе дата, выбираем событие
    """
    correct_date, correct_event = q_item
    distractors = smart_distractors(correct_date, correct_event, mode, n=3)

    if mode == "date":
        question_text = f"📖 <b>Событие:</b>\n{correct_event}\n\n❓ <i>Выберите правильную дату:</i>"
        options = [(correct_date, True)] + [(d, False) for d, _ in distractors]
    else:
        question_text = f"📅 <b>Дата:</b> {correct_date}\n\n❓ <i>Выберите правильное событие:</i>"
        options = [(correct_event, True)] + [(e, False) for _, e in distractors]

    random.shuffle(options)
    return {
        "question": question_text,
        "options": options,        # list of (text, is_correct)
        "correct_date": correct_date,
        "correct_event": correct_event,
    }


# ─── Клавиатуры ───────────────────────────────────────────────────────────────

def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Учить все даты", callback_data="mode_all")],
        [
            InlineKeyboardButton("🔟 10 вопросов", callback_data="mode_10"),
            InlineKeyboardButton("2️⃣0️⃣ 20 вопросов", callback_data="mode_20"),
        ],
        [InlineKeyboardButton("🎯 30 вопросов", callback_data="mode_30")],
        [
            InlineKeyboardButton("📅 Дата → событие", callback_data="qtype_event"),
            InlineKeyboardButton("📖 Событие → дата", callback_data="qtype_date"),
        ],
        [InlineKeyboardButton("🎲 Смешанный режим", callback_data="qtype_mixed")],
    ])

def quiz_options_keyboard(options: list, q_index: int) -> InlineKeyboardMarkup:
    buttons = []
    labels = ["A", "B", "C", "D"]
    for i, (text, _) in enumerate(options):
        buttons.append([InlineKeyboardButton(
            f"{labels[i]}. {text[:60]}{'…' if len(text)>60 else ''}",
            callback_data=f"ans_{q_index}_{i}"
        )])
    return InlineKeyboardMarkup(buttons)

def result_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏠 В меню", callback_data="go_menu")],
        [InlineKeyboardButton("🔄 Ещё раз", callback_data="restart")],
    ])


# ─── Хендлеры ─────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    text = (
        "👋 <b>Привет! Я помогу тебе выучить исторические даты.</b>\n\n"
        "Выбери количество вопросов и тип проверки:\n"
        "• <b>Дата → событие</b>: видишь дату, выбираешь событие\n"
        "• <b>Событие → дата</b>: видишь событие, выбираешь дату\n"
        "• <b>Смешанный</b>: оба типа вперемешку\n\n"
        "Сначала выбери количество вопросов, затем тип:"
    )
    await update.message.reply_html(text, reply_markup=main_menu_keyboard())


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ── Настройка режима ─────────────────────────────────────────────────────
    if data.startswith("mode_"):
        val = data.split("_")[1]
        if val == "all":
            context.user_data["count"] = len(ALL_DATES)
        else:
            context.user_data["count"] = int(val)
        await query.edit_message_text(
            f"✅ Выбрано вопросов: <b>{'все' if val=='all' else val}</b>\n\n"
            "Теперь выбери тип проверки:",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("📅 Дата → событие", callback_data="qtype_event"),
                    InlineKeyboardButton("📖 Событие → дата", callback_data="qtype_date"),
                ],
                [InlineKeyboardButton("🎲 Смешанный режим", callback_data="qtype_mixed")],
            ])
        )
        return

    if data.startswith("qtype_"):
        if "count" not in context.user_data:
            context.user_data["count"] = 10
        qtype = data.split("_")[1]
        context.user_data["qtype"] = qtype
        await start_quiz(query, context)
        return

    if data == "go_menu":
        context.user_data.clear()
        await query.edit_message_text(
            "🏠 <b>Главное меню</b>\n\nВыбери режим:",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard()
        )
        return

    if data == "restart":
        await start_quiz(query, context)
        return

    # ── Ответ на вопрос ──────────────────────────────────────────────────────
    if data.startswith("ans_"):
        _, q_idx, ans_idx = data.split("_")
        q_idx, ans_idx = int(q_idx), int(ans_idx)

        questions = context.user_data.get("questions", [])
        current = context.user_data.get("current", 0)

        if q_idx != current:
            return  # устаревшая кнопка

        q = questions[q_idx]
        chosen_text, is_correct = q["options"][ans_idx]

        if is_correct:
            context.user_data["score"] = context.user_data.get("score", 0) + 1
            feedback = "✅ <b>Верно!</b>"
        else:
            correct_answer = next(t for t, c in q["options"] if c)
            feedback = f"❌ <b>Неверно!</b>\nПравильный ответ: <i>{correct_answer}</i>"

        # Показываем полный правильный блок дата↔событие
        feedback += (
            f"\n\n📅 <b>Дата:</b> {q['correct_date']}\n"
            f"📖 <b>Событие:</b> {q['correct_event']}"
        )

        next_idx = current + 1
        context.user_data["current"] = next_idx

        if next_idx < len(questions):
            feedback += f"\n\n<i>Вопрос {next_idx+1} из {len(questions)}</i>"
            next_q = questions[next_idx]
            feedback += f"\n\n{next_q['question']}"
            await query.edit_message_text(
                feedback,
                parse_mode="HTML",
                reply_markup=quiz_options_keyboard(next_q["options"], next_idx)
            )
        else:
            # Итог
            score = context.user_data.get("score", 0)
            total = len(questions)
            pct = round(score / total * 100)
            if pct >= 90:
                grade = "🏆 Отлично!"
            elif pct >= 70:
                grade = "👍 Хорошо!"
            elif pct >= 50:
                grade = "📈 Неплохо, продолжай!"
            else:
                grade = "📚 Нужно повторить!"

            result_text = (
                f"{feedback}\n\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🏁 <b>Результат: {score}/{total} ({pct}%)</b>\n"
                f"{grade}"
            )
            await query.edit_message_text(
                result_text,
                parse_mode="HTML",
                reply_markup=result_keyboard()
            )


async def start_quiz(query, context: ContextTypes.DEFAULT_TYPE):
    count = context.user_data.get("count", 10)
    qtype = context.user_data.get("qtype", "mixed")

    pool = ALL_DATES.copy()
    random.shuffle(pool)
    pool = pool[:min(count, len(pool))]

    questions = []
    for item in pool:
        if qtype == "mixed":
            mode = random.choice(["date", "event"])
        elif qtype == "date":
            mode = "date"
        else:
            mode = "event"
        questions.append(build_question(item, mode))

    context.user_data["questions"] = questions
    context.user_data["current"] = 0
    context.user_data["score"] = 0

    first = questions[0]
    header = (
        f"🚀 <b>Начинаем! {len(questions)} вопрос{'ов' if len(questions)!=1 else ''}.</b>\n\n"
        f"<i>Вопрос 1 из {len(questions)}</i>\n\n"
    )
    await query.edit_message_text(
        header + first["question"],
        parse_mode="HTML",
        reply_markup=quiz_options_keyboard(first["options"], 0)
    )


# ─── Запуск ───────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    logger.info("Бот запущен...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
