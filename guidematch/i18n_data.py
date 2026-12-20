"""Multilingual dictionaries (kk, ru, en) and currency/label helpers."""

from __future__ import annotations

from datetime import date

SUPPORTED_LANGS = ("kk", "ru", "en")

FEE_RATE = 0.12
FEE_MIN = 0.10
FEE_MAX = 0.15

KK: dict[str, str] = {
    "brand": "GuideMatch",
    "tag": "Жергілікті гидтер",
    "navTours": "Турлар",
    "navGuides": "Гидтер",
    "navBookings": "Брондар",
    "heroKicker": "Ауыл және тау",
    "heroTitle": "Жергілікті гидті бір бронмен табыңыз",
    "heroBody": (
        "Алтай, Іле Алатауы, Шарын, Бурабай, Маңғыстау. Тексерілген гид, бағыт Қазақстан картасында, "
        "төлем тур біткенше ұсталады. Комиссия тек тур құнынан."
    ),
    "heroPrimary": "Картадан қарау",
    "heroSecondary": "Гидтер",
    "searchPlaceholder": "Шарын, Алтай, Бурабай…",
    "searchSubmit": "Іздеу",
    "fromLabel": "Қайдан",
    "fromPlaceholder": "Алматы немесе Астана",
    "demo": "Пилоттық каталог. Баға, гид және бағыт — демонстрация, нақты төлем алынбайды.",
    "feeLabel": "Комиссия",
    "feeValue": "10–15%",
    "feeNote": "Тек аяқталған тур құнынан. Гидке абонент жоқ. Пилотта есеп 12%.",
    "feeYouPay": "Турист төлейді",
    "feePlatform": "Платформа",
    "feeGuide": "Гидке кейін",
    "exampleLow": "25 000 ₸ тур",
    "exampleHigh": "80 000 ₸ тур",
    "mapTitle": "Турлар Қазақстан картасында",
    "mapNote": "Машина — шоссе. Жаяу және ат — соқпақ, егер OSRM қайтадан тас жол берсе. Джип — грунт (трек).",
    "mapLoading": "Карта ашылып жатыр",
    "mapOpen": "Турды ашу",
    "mapRoad": "Көлік жолы",
    "mapHorse": "Ат немесе аралас",
    "mapFoot": "Жаяу соқпақ",
    "km": "км",
    "filtersRegion": "Аймақ",
    "filtersTransport": "Көлік",
    "filtersDifficulty": "Күрделілік",
    "filtersAll": "Барлығы",
    "filtersEmpty": "Бұл сүзгіге тур жоқ.",
    "filtersClear": "Сүзгіні тазалау",
    "diffEasy": "Жеңіл",
    "diffModerate": "Орташа",
    "diffHard": "Қиын",
    "trCar": "Көлік",
    "trSuv": "4×4",
    "trBus": "Автобус",
    "trHorse": "Ат",
    "trMixed": "Көлік және жаяу",
    "trHike": "Жаяу",
    "perPerson": "адамға",
    "day": "күн",
    "days": "күн",
    "verified": "Тексерілген",
    "viewTour": "Тур",
    "onMap": "Картада",
    "featured": "Таңдаулы турлар",
    "allTours": "Барлық тур",
    "stepsKicker": "Қалай жұмыс істейді",
    "stepsTitle": "Төрт қадам",
    "step1": "Бағыт пен күн",
    "step1t": "Аймақ, тіл және көлік түрін таңдайсыз.",
    "step2": "Гидті салыстыру",
    "step2t": "Профильде ауыл, тәжірибе және маршрут.",
    "step3": "Бронь және төлем",
    "step3t": "Ақша тур аяқталғанша эскроуда тұрады.",
    "step4": "Комиссия",
    "step4t": "GuideMatch 12% ұстайды, қалғаны гидке кетеді.",
    "whoKicker": "Кімге",
    "whoTitle": "Кім төлейді, кім табады",
    "whoTravel": "Туристер",
    "whoTravelt": "Экотуризм, треккинг, бір күндік шығу. Қазақстан және шетел.",
    "whoGuide": "Гидтер",
    "whoGuidet": "Ауыл және тау. Абонент жоқ — тек өткен турдан үлес.",
    "whoPartner": "Серіктес",
    "whoPartnert": "Шағын оператор жергілікті орындаушыны осы жерден табады.",
    "pilotKicker": "Сұрау",
    "pilotTitle": "Алдымен бір тау",
    "pilotBody": "Бірінші маусым: бір аймақта 30 гид, қолмен тексеру, комиссияның жұмысын дәлелдеу.",
    "pilotChip": "90 күн · 1 аймақ · 30 гид",
    "bookingTitle": "Бронь",
    "bookingDate": "Күн",
    "bookingPeople": "Адам",
    "bookingPay": "Төлем",
    "bookingFee": "Комиссия 12%",
    "bookingPayout": "Гидке турдан кейін",
    "bookingHold": "Эскроуға ұстау",
    "bookingHeld": "Төлем эскроуда",
    "bookingDemo": "Демо: картадан ақша кетпейді. 24 сағат бұрын бас тарту тегін деп есептеледі.",
    "bookingNeedDate": "Күнді таңдаңыз",
    "bookingCancel": "Бас тарту",
    "bookingEmpty": "Әзірге бронь жоқ.",
    "bookingWhen": "Күні",
    "bookingStatus": "Эскроу",
    "bookingMine": "Менің брондарым",
    "guideTours": "Турлары",
    "guideYears": "жыл тәжірибе",
    "guideLangs": "Тілдер",
    "detailRoute": "Бағыт",
    "detailMeeting": "Кездесу",
    "detailIncludes": "Кіреді",
    "detailAbout": "Гид",
    "detailBack": "Турларға қайту",
    "detailSchematic": "Көлік — шоссе. Жаяу мен ат — соқпақ гидтікі, егер желі тас жолды қайтарса. Джип грунтпен жүреді.",
    "detailNoRoad": "Бұл тур жаяу немесе атпен. Картада соқпақ, тас жол емес.",
    "daysShort": "күн",
    "nightsShort": "түн",
    "includesShort": "Бағаға кіреді",
    "bookCta": "Күнді таңдау",
    "profileCar": "машина",
    "profileFoot": "жаяу",
    "profileJeep": "джип",
    "profileTrail": "соқпақ",
    "profileWait": "…",
    "profileSketch": "сызба",
    "departuresTitle": "Шығу күндері",
    "spotsLeft": "орын қалды",
    "spotsNone": "орын жоқ",
    "bookingFull": "Бұл күнге орын жетпейді",
    "missingTitle": "Тур табылмады",
    "missingBody": "Каталогқа оралыңыз.",
    "footerPhotos": "Фотосуреттер: Wikimedia Commons",
    "footerLine": "Комиссия тур құнынан. Гид абонент төлемейді.",
    "catalogCount": "пилоттық тур",
    "guideCount": "гид",
    "langNameKk": "Қаз",
    "langNameRu": "Рус",
    "langNameEn": "Eng",
    "regionWord": "аймақ",
    "gapKicker": "Мәселе",
    "gapTitle": "Неге бұл платформа",
    "gap1": "Гид көрінбейді",
    "gap1t": "Ауылдағы гидті таныс пен желі арқылы іздейді. Баға, күн және бағыт алдын ала жоқ.",
    "gap2": "Абонент ауыр",
    "gap2t": "Шағын гид ай сайын төлей алмайды. Комиссия тек өткен турдан.",
    "gap3": "Төлем ашық емес",
    "gap3t": "Ақша тур біткенше эскроуда. 12% платформаға, қалғаны гидке.",
    "calcTitle": "Комиссияны өзіңіз көріңіз",
    "calcPrice": "Баға, адамға",
    "calcHint": "Сырғытпаны жылжытыңыз — төлем, 12% және гидтің үлесі бірден өзгереді.",
    "nightLabel": "түндеу",
}

RU: dict[str, str] = {
    "brand": "GuideMatch",
    "tag": "Местные гиды",
    "navTours": "Туры",
    "navGuides": "Гиды",
    "navBookings": "Брони",
    "heroKicker": "Сёла и горы",
    "heroTitle": "Местный гид — одна бронь",
    "heroBody": (
        "Алтай, Заилийский Алатау, Чарын, Бурабай, Мангистау. Проверенный гид, маршрут на карте Казахстана, "
        "оплата держится до конца тура. Комиссия только из стоимости тура."
    ),
    "heroPrimary": "Смотреть на карте",
    "heroSecondary": "Гиды",
    "searchPlaceholder": "Чарын, Алтай, Бурабай…",
    "searchSubmit": "Найти",
    "fromLabel": "Откуда",
    "fromPlaceholder": "Алматы или Астана",
    "demo": "Пилотный каталог. Цены, гиды и маршруты — демонстрация, деньги не списываются.",
    "feeLabel": "Комиссия",
    "feeValue": "10–15%",
    "feeNote": "Только из стоимости завершённого тура. Абонентки для гида нет. В пилоте ставка 12%.",
    "feeYouPay": "Турист платит",
    "feePlatform": "Платформа",
    "feeGuide": "Гиду после тура",
    "exampleLow": "Тур 25 000 ₸",
    "exampleHigh": "Тур 80 000 ₸",
    "mapTitle": "Туры на карте Казахстана",
    "mapNote": "Машина — шоссе. Пешком и верхом — тропа, если OSRM снова рисует трассу. Джип идёт по грунту.",
    "mapLoading": "Открываем карту",
    "mapOpen": "Открыть тур",
    "mapRoad": "Дорога",
    "mapHorse": "Лошадь или смешанный",
    "mapFoot": "Пешая тропа",
    "km": "км",
    "filtersRegion": "Регион",
    "filtersTransport": "Транспорт",
    "filtersDifficulty": "Сложность",
    "filtersAll": "Все",
    "filtersEmpty": "Под этот фильтр туров нет.",
    "filtersClear": "Сбросить фильтр",
    "diffEasy": "Легко",
    "diffModerate": "Средне",
    "diffHard": "Сложно",
    "trCar": "Авто",
    "trSuv": "4×4",
    "trBus": "Автобус",
    "trHorse": "Лошадь",
    "trMixed": "Авто и пешком",
    "trHike": "Пешком",
    "perPerson": "с человека",
    "day": "день",
    "days": "дня",
    "verified": "Проверен",
    "viewTour": "Тур",
    "onMap": "На карте",
    "featured": "Из каталога",
    "allTours": "Все туры",
    "stepsKicker": "Как это работает",
    "stepsTitle": "Четыре шага",
    "step1": "Направление и дата",
    "step1t": "Регион, язык и тип дороги.",
    "step2": "Сравнить гида",
    "step2t": "В профиле село, опыт и маршрут.",
    "step3": "Бронь и оплата",
    "step3t": "Деньги в эскроу до конца тура.",
    "step4": "Комиссия",
    "step4t": "GuideMatch удерживает 12%, остальное уходит гиду.",
    "whoKicker": "Кому",
    "whoTitle": "Кто платит, кто находит работу",
    "whoTravel": "Туристы",
    "whoTravelt": "Экотуризм, треккинг, выезд на день. Казахстан и гости.",
    "whoGuide": "Гиды",
    "whoGuidet": "Село и горы. Без абонентки — доля только с прошедшего тура.",
    "whoPartner": "Партнёры",
    "whoPartnert": "Небольшой оператор находит местного исполнителя здесь.",
    "pilotKicker": "Запрос",
    "pilotTitle": "Сначала одна гора",
    "pilotBody": "Первый сезон: 30 гидов в одном районе, ручная проверка, доказательство комиссии.",
    "pilotChip": "90 дней · 1 район · 30 гидов",
    "bookingTitle": "Бронь",
    "bookingDate": "Дата",
    "bookingPeople": "Человек",
    "bookingPay": "Оплата",
    "bookingFee": "Комиссия 12%",
    "bookingPayout": "Гиду после тура",
    "bookingHold": "Удержать в эскроу",
    "bookingHeld": "Оплата в эскроу",
    "bookingDemo": "Демо: деньги с карты не списываются. Отмена за 24 часа считается бесплатной.",
    "bookingNeedDate": "Выберите дату",
    "bookingCancel": "Отменить",
    "bookingEmpty": "Броней пока нет.",
    "bookingWhen": "Дата",
    "bookingStatus": "Эскроу",
    "bookingMine": "Мои брони",
    "guideTours": "Туры",
    "guideYears": "лет опыта",
    "guideLangs": "Языки",
    "detailRoute": "Маршрут",
    "detailMeeting": "Встреча",
    "detailIncludes": "Входит",
    "detailAbout": "Гид",
    "detailBack": "К турам",
    "detailSchematic": "Машина — по шоссе. Пеший и конный маршрут — тропа гида, если сеть возвращает трассу. Джип предпочитает грунт.",
    "detailNoRoad": "Этот тур пешком или верхом. На карте тропа, не шоссе.",
    "daysShort": "дн.",
    "nightsShort": "ноч.",
    "includesShort": "В цене",
    "bookCta": "Выбрать дату",
    "profileCar": "машина",
    "profileFoot": "пешком",
    "profileJeep": "джип",
    "profileTrail": "тропа",
    "profileWait": "…",
    "profileSketch": "схема",
    "departuresTitle": "Даты выезда",
    "spotsLeft": "мест осталось",
    "spotsNone": "мест нет",
    "bookingFull": "На эту дату мест не хватает",
    "missingTitle": "Тур не найден",
    "missingBody": "Вернитесь в каталог.",
    "footerPhotos": "Фотографии: Wikimedia Commons",
    "footerLine": "Комиссия из стоимости тура. Гид не платит абонентку.",
    "catalogCount": "пилотных тура",
    "guideCount": "гида",
    "langNameKk": "Қаз",
    "langNameRu": "Рус",
    "langNameEn": "Eng",
    "regionWord": "региона",
    "gapKicker": "Проблема",
    "gapTitle": "Зачем эта платформа",
    "gap1": "Гида не видно",
    "gap1t": "Сельского гида ищут через знакомых. Цены, даты и маршрута заранее нет.",
    "gap2": "Абонентка неподъёмна",
    "gap2t": "Небольшой гид не может платить каждый месяц. Доля только с прошедшего тура.",
    "gap3": "Оплата непрозрачна",
    "gap3t": "Деньги в эскроу до конца тура. 12% платформе, остальное гиду.",
    "calcTitle": "Посчитайте комиссию сами",
    "calcPrice": "Цена с человека",
    "calcHint": "Двигайте ползунок — оплата, 12% и доля гида меняются сразу.",
    "nightLabel": "ночёвка",
}

EN: dict[str, str] = {
    "brand": "GuideMatch",
    "tag": "Local guides",
    "navTours": "Tours",
    "navGuides": "Guides",
    "navBookings": "Bookings",
    "heroKicker": "Villages and mountains",
    "heroTitle": "A local guide, in one booking",
    "heroBody": (
        "Altai, the Ile Alatau, Charyn, Burabay, Mangystau. A checked guide, the route on a map of Kazakhstan, "
        "payment held until the tour ends. The commission comes only from the tour price."
    ),
    "heroPrimary": "Open the map",
    "heroSecondary": "Guides",
    "searchPlaceholder": "Charyn, Altai, Burabay…",
    "searchSubmit": "Search",
    "fromLabel": "From",
    "fromPlaceholder": "Almaty or Astana",
    "demo": "Pilot catalog. Prices, guides, and routes are a demonstration — nothing is charged.",
    "feeLabel": "Commission",
    "feeValue": "10–15%",
    "feeNote": "Taken only from a completed tour. No subscription for the guide. The pilot rate is 12%.",
    "feeYouPay": "Traveler pays",
    "feePlatform": "Platform",
    "feeGuide": "Guide after the tour",
    "exampleLow": "25,000 ₸ tour",
    "exampleHigh": "80,000 ₸ tour",
    "mapTitle": "Tours on the map of Kazakhstan",
    "mapNote": "Car follows the highway. On foot and horseback stay on the trail when OSRM would draw the road. Jeep prefers dirt tracks.",
    "mapLoading": "Opening the map",
    "mapOpen": "Open tour",
    "mapRoad": "Road",
    "mapHorse": "Horse or mixed",
    "mapFoot": "Footpath",
    "km": "km",
    "filtersRegion": "Region",
    "filtersTransport": "Transport",
    "filtersDifficulty": "Difficulty",
    "filtersAll": "All",
    "filtersEmpty": "No tours match this filter.",
    "filtersClear": "Clear filters",
    "diffEasy": "Easy",
    "diffModerate": "Moderate",
    "diffHard": "Hard",
    "trCar": "Car",
    "trSuv": "4×4",
    "trBus": "Bus",
    "trHorse": "Horse",
    "trMixed": "Car and hike",
    "trHike": "On foot",
    "perPerson": "per person",
    "day": "day",
    "days": "days",
    "verified": "Verified",
    "viewTour": "Tour",
    "onMap": "On the map",
    "featured": "From the catalog",
    "allTours": "All tours",
    "stepsKicker": "How it works",
    "stepsTitle": "Four steps",
    "step1": "Place and date",
    "step1t": "Region, language, and how you travel.",
    "step2": "Compare a guide",
    "step2t": "Village, experience, and the route.",
    "step3": "Book and pay",
    "step3t": "The money stays in escrow until the tour ends.",
    "step4": "Commission",
    "step4t": "GuideMatch keeps 12%. The rest goes to the guide.",
    "whoKicker": "Who",
    "whoTitle": "Who pays, who gets the work",
    "whoTravel": "Travelers",
    "whoTravelt": "Ecotourism, trekking, a day out. Kazakhstan and visitors.",
    "whoGuide": "Guides",
    "whoGuidet": "Village and mountain. No subscription — a share only after the tour.",
    "whoPartner": "Partners",
    "whoPartnert": "A small operator finds a local guide here.",
    "pilotKicker": "The ask",
    "pilotTitle": "One mountain first",
    "pilotBody": "First season: 30 guides in one district, checked by hand, to prove the commission.",
    "pilotChip": "90 days · 1 district · 30 guides",
    "bookingTitle": "Booking",
    "bookingDate": "Date",
    "bookingPeople": "People",
    "bookingPay": "You pay",
    "bookingFee": "12% commission",
    "bookingPayout": "Guide after the tour",
    "bookingHold": "Hold in escrow",
    "bookingHeld": "Payment held",
    "bookingDemo": "Demo: nothing is charged to a card. Cancel 24 hours ahead and the hold is free.",
    "bookingNeedDate": "Choose a date",
    "bookingCancel": "Cancel",
    "bookingEmpty": "No bookings yet.",
    "bookingWhen": "Date",
    "bookingStatus": "Escrow",
    "bookingMine": "My bookings",
    "guideTours": "Tours",
    "guideYears": "years guiding",
    "guideLangs": "Languages",
    "detailRoute": "Route",
    "detailMeeting": "Meeting",
    "detailIncludes": "Included",
    "detailAbout": "Guide",
    "detailBack": "Back to tours",
    "detailSchematic": (
        "A car follows the highway. A hike or a horse route keeps the guide's trail when the network returns a road. "
        "A jeep prefers tracks."
    ),
    "detailNoRoad": "This tour is on foot or horseback. The map shows a trail, not a highway.",
    "daysShort": "d",
    "nightsShort": "nights",
    "includesShort": "Included",
    "bookCta": "Pick a date",
    "profileCar": "car",
    "profileFoot": "on foot",
    "profileJeep": "jeep",
    "profileTrail": "trail",
    "profileWait": "…",
    "profileSketch": "sketch",
    "departuresTitle": "Departure dates",
    "spotsLeft": "seats left",
    "spotsNone": "full",
    "bookingFull": "Not enough seats on this date",
    "missingTitle": "Tour not found",
    "missingBody": "Return to the catalog.",
    "footerPhotos": "Photographs: Wikimedia Commons",
    "footerLine": "Commission comes from the tour price. Guides pay no subscription.",
    "catalogCount": "pilot tours",
    "guideCount": "guides",
    "langNameKk": "Қаз",
    "langNameRu": "Рус",
    "langNameEn": "Eng",
    "regionWord": "regions",
    "gapKicker": "The gap",
    "gapTitle": "Why this platform",
    "gap1": "The guide is invisible",
    "gap1t": "A village guide is found through friends. Price, date, and route are not known ahead.",
    "gap2": "A subscription is too heavy",
    "gap2t": "A small guide cannot pay every month. The share comes only after the tour.",
    "gap3": "Payment is opaque",
    "gap3t": "Money stays in escrow until the tour ends. 12% to the platform, the rest to the guide.",
    "calcTitle": "See the commission yourself",
    "calcPrice": "Price per person",
    "calcHint": "Move the slider — the payment, the 12%, and the guide’s share update at once.",
    "nightLabel": "overnight",
}

DICTIONARIES: dict[str, dict[str, str]] = {"kk": KK, "ru": RU, "en": EN}

MONTH_NAMES: dict[str, tuple[str, ...]] = {
    "kk": ("қаң.", "ақп.", "нау.", "сәу.", "мам.", "мау.", "шіл.", "там.", "қыр.", "қаз.", "қар.", "жел."),
    "ru": ("янв.", "февр.", "мар.", "апр.", "мая", "июн.", "июл.", "авг.", "сент.", "окт.", "нояб.", "дек."),
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
}


def get_dict(lang: str) -> dict[str, str]:
    """Return translation dictionary for the given language code."""
    return DICTIONARIES.get(lang, KK)


def quote(price_kzt: int, people: int) -> dict[str, int]:
    """Calculate total payment, 12% platform fee, and guide payout."""
    pay = int(price_kzt) * int(people)
    fee = round(pay * FEE_RATE)
    return {"pay": pay, "fee": fee, "payout": pay - fee}


def format_kzt(value: int | float) -> str:
    """Format tenge amount with non-breaking space thousands separators."""
    rounded = round(value)
    sign = "-" if rounded < 0 else ""
    digits = f"{abs(rounded):,}".replace(",", "\u00a0")
    return f"{sign}{digits} ₸"


def day_label(days: int, lang: str) -> str:
    """Format localized tour duration label."""
    if lang == "en":
        return f"{days} {'day' if days == 1 else 'days'}"
    if lang == "kk":
        return f"{days} күн"
    mod10 = days % 10
    mod100 = days % 100
    if mod10 == 1 and mod100 != 11:
        return f"{days} день"
    if 2 <= mod10 <= 4 and (mod100 < 12 or mod100 > 14):
        return f"{days} дня"
    return f"{days} дней"


def lang_list(codes: list[str]) -> str:
    """Format guide spoken languages list."""
    names = {"kk": "қаз", "ru": "рус", "en": "en"}
    return " · ".join(names.get(code, code) for code in codes)


def transport_label(transport: str, t: dict[str, str]) -> str:
    """Return localized transport mode label."""
    mapping = {
        "car": t["trCar"],
        "suv": t["trSuv"],
        "bus": t["trBus"],
        "horse": t["trHorse"],
        "mixed": t["trMixed"],
        "hike": t["trHike"],
    }
    return mapping.get(transport, transport)


def difficulty_label(difficulty: str, t: dict[str, str]) -> str:
    """Return localized difficulty label."""
    if difficulty == "easy":
        return t["diffEasy"]
    if difficulty == "hard":
        return t["diffHard"]
    return t["diffModerate"]


def format_short_day(iso_day: str | date, lang: str) -> str:
    """Format an ISO date as a short localized day + month string."""
    if isinstance(iso_day, str):
        parsed = date.fromisoformat(iso_day)
    else:
        parsed = iso_day
    months = MONTH_NAMES.get(lang, MONTH_NAMES["kk"])
    month_label = months[parsed.month - 1]
    if lang == "en":
        return f"{parsed.day} {month_label}"
    return f"{parsed.day} {month_label}"
