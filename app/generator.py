
import random
import re
from dataclasses import dataclass

RNG = random.SystemRandom()

VOWELS = "aeiou"
CONSONANTS = "bcdfghjklmnprstvwxz"
ALPHABET = VOWELS + CONSONANTS

STYLES = {
    "luxury": "Luxury",
    "minimal": "Minimal",
    "cyber": "Cyber",
    "dark": "Dark",
    "soft": "Soft",
    "rare": "Rare",
    "abstract": "Abstract",
    "brand": "Brand",
    "future": "Futuristic",
    "organic": "Organic",
    "mono": "Mono",
}

STYLE_PREFIXES = {
    "luxury": ["vel", "aur", "el", "vex", "lor"],
    "minimal": ["lin", "neo", "avi", "elo", "uni"],
    "cyber": ["cy", "xen", "nex", "vyr", "zy"],
    "dark": ["nyx", "mor", "rav", "no", "vor"],
    "soft": ["lumi", "sora", "mio", "elu", "nari"],
    "rare": ["qor", "zai", "vex", "ix", "qae"],
    "abstract": ["ae", "io", "uxa", "evo", "ori"],
    "brand": ["voro", "nexa", "avro", "zelo", "kivo"],
    "future": ["zy", "xio", "nex", "aero", "vyn"],
    "organic": ["luma", "nori", "savi", "melo", "runa"],
    "mono": ["uno", "lin", "sol", "ora", "elo"],
}

STYLE_SUFFIXES = {
    "luxury": ["ora", "elle", "ium", "is", "a"],
    "minimal": ["io", "on", "el", "in", "o"],
    "cyber": ["ex", "ix", "yx", "on", "x"],
    "dark": ["yx", "or", "en", "ix", "um"],
    "soft": ["ia", "elle", "una", "omi", "a"],
    "rare": ["yx", "ix", "ae", "q", "or"],
    "abstract": ["ae", "io", "ua", "yx", "en"],
    "brand": ["ora", "ivo", "exa", "aro", "io"],
    "future": ["ix", "ion", "yx", "ex", "on"],
    "organic": ["ora", "ena", "umi", "ia", "a"],
    "mono": ["io", "en", "a", "o", "i"],
}

SYLLABLES = [
    "ae", "ai", "al", "ar", "av", "ax",
    "el", "en", "er", "ev", "ex",
    "ia", "io", "ir", "iv", "ix",
    "ka", "ke", "ki", "ko",
    "la", "le", "li", "lo", "lu",
    "ma", "me", "mi", "mo",
    "na", "ne", "ni", "no",
    "or", "ra", "re", "ri", "ro",
    "sa", "se", "si", "so",
    "ta", "te", "ti", "to",
    "va", "ve", "vi", "vo",
    "za", "ze", "zi", "zo",
]

COMMON_NAMES = {
    "alex", "anna", "david", "maria", "maxim",
    "daniel", "sarah", "oliver", "sofia", "mark",
    "michael", "luca", "emma", "adam", "nikita",
    "john", "james", "peter", "paul", "alice",
}


@dataclass
class Candidate:
    username: str
    score: int
    style: str
    length: int
    details: dict[str, int]


def is_valid(username: str) -> bool:
    """Проверка формата кандидата."""
    return bool(
        re.fullmatch(r"[a-z]{5,15}", username)
    )


def vowel_ratio(username: str) -> float:
    return sum(
        char in VOWELS for char in username
    ) / len(username)


def has_bad_repetition(username: str) -> bool:
    if re.search(r"(.)\1{2,}", username):
        return True

    if re.search(r"(.)\1(.)\2", username):
        return True

    return False


def has_bad_cluster(username: str) -> bool:
    return bool(
        re.search(r"[bcdfghjklmnpqrstvwxyz]{4,}", username)
    )


def is_obvious_name(username: str) -> bool:
    return username in COMMON_NAMES


def build_candidate(style: str, length: int) -> str:
    """Создаёт сочетание букв в выбранном стиле."""

    prefixes = STYLE_PREFIXES.get(
        style, STYLE_PREFIXES["abstract"]
    )

    suffixes = STYLE_SUFFIXES.get(
        style, STYLE_SUFFIXES["abstract"]
    )

    for _ in range(50):
        prefix = RNG.choice(prefixes)
        middle = RNG.choice(SYLLABLES)
        suffix = RNG.choice(suffixes)

        candidate = prefix + middle + suffix

        if len(candidate) > length:
            candidate = candidate[:length]

        while len(candidate) < length:
            candidate += RNG.choice(ALPHABET)

        candidate = candidate[:length]

        if is_valid(candidate):
            return candidate

    return "".join(
        RNG.choice(ALPHABET)
        for _ in range(length)
    )


def score_candidate(username: str) -> dict[str, int]:
    """Оценка кандидата по пяти критериям."""

    ratio = vowel_ratio(username)

    beauty = 20
    sound = 16
    memorability = 16
    originality = 16
    usability = 12

    # Баланс гласных
    if 0.25 <= ratio <= 0.50:
        beauty += 5
        sound += 4
    elif ratio < 0.15 or ratio > 0.65:
        beauty -= 7
        sound -= 7

    # Короткие варианты легче запоминать
    if len(username) <= 6:
        memorability += 4
        usability += 3

    # Неудачные повторы
    if has_bad_repetition(username):
        beauty -= 8
        memorability -= 6

    # Слишком длинные группы согласных
    if has_bad_cluster(username):
        sound -= 8
        usability -= 5

    # Очевидные имена
    if is_obvious_name(username):
        originality -= 12

    # Разнообразие букв
    unique_ratio = len(set(username)) / len(username)

    if unique_ratio >= 0.85:
        originality += 3
        memorability += 2
    elif unique_ratio < 0.55:
        originality -= 5

    # Легче читать, когда есть гласные между согласными
    if re.search(r"[bcdfghjklmnpqrstvwxyz]{3}", username):
        sound -= 3

    return {
        "beauty": max(0, min(25, beauty)),
        "sound": max(0, min(20, sound)),
        "memorability": max(0, min(20, memorability)),
        "originality": max(0, min(20, originality)),
        "usability": max(0, min(15, usability)),
    }


def generate(
    amount: int = 12,
    min_length: int = 5,
    max_length: int = 15,
    style: str = "abstract",
    elite: bool = False,
) -> list[Candidate]:

    amount = max(1, min(amount, 48))

    if style not in STYLES:
        style = "abstract"

    if elite:
        min_length = 5
        max_length = 6

    min_length = max(5, min(min_length, 15))
    max_length = max(min_length, min(max_length, 15))

    found = {}
    attempts = 0
    max_attempts = amount * 150

    while len(found) < amount and attempts < max_attempts:
        attempts += 1

        length = RNG.randint(
            min_length,
            max_length
        )

        username = build_candidate(style, length)

        if not is_valid(username):
            continue

        if username in found:
            continue

        if has_bad_repetition(username):
            continue

        if has_bad_cluster(username):
            continue

        if is_obvious_name(username):
            continue

        details = score_candidate(username)
        total = sum(details.values())

        # Более строгий отбор для Elite
        if elite and total < 75:
            continue

        found[username] = Candidate(
            username=username,
            score=total,
            style=STYLES[style],
            length=len(username),
            details=details,
        )

    return sorted(
        found.values(),
        key=lambda item: item.score,
        reverse=True,
    )
