from itertools import product
from random import SystemRandom

_rng = SystemRandom()

PARTS = {
    "luxury": {
        "starts": ["au", "vel", "lux", "el", "iv", "ora", "roy", "zen", "ari", "vex"],
        "ends": ["ra", "is", "on", "io", "en", "or", "ia", "el", "ex", "a"],
    },
    "minimal": {
        "starts": ["neo", "avi", "aro", "eli", "nex", "ari", "uno", "sol", "ren", "kai"],
        "ends": ["vo", "ra", "on", "io", "en", "ix", "a", "el", "or", "is"],
    },
    "cyber": {
        "starts": ["vex", "zyn", "nex", "ky", "xen", "zer", "vox", "nyx", "hex", "ry"],
        "ends": ["on", "ix", "or", "yn", "io", "ex", "ar", "en", "is", "a"],
    },
    "soft": {
        "starts": ["lu", "mi", "so", "no", "ae", "el", "luna", "mira", "sora", "lumi", "nora", "aeri"],
        "ends": ["na", "mi", "ra", "lia", "no", "sa", "ri", "el", "ora", "ena", "ira"],
    },
    "rare": {
        "starts": ["qor", "zy", "va", "xyr", "ae", "or", "vey", "ryl", "zae", "ivo"],
        "ends": ["ix", "en", "ora", "yx", "io", "une", "ex", "ar", "el"],
    },
}

LABELS = {
    "luxury": "💎 LUXURY",
    "minimal": "◻️ MINIMAL",
    "cyber": "⚡ CYBER",
    "soft": "☁️ SOFT",
    "rare": "✦ RARE",
}

VOWELS = set("aeiou")

def _score(name: str) -> int:
    score = 0
    for a, b in zip(name, name[1:]):
        if (a in VOWELS) != (b in VOWELS):
            score += 2
        if a == b:
            score -= 5
    if any(x in name for x in ("qz", "xq", "jj", "ww")):
        score -= 8
    if name[0] in VOWELS:
        score += 1
    return score

def generate(length: int, category: str, amount: int = 12) -> list[str]:
    if length not in (5, 6) or category not in PARTS:
        raise ValueError("Unsupported length or category")

    cfg = PARTS[category]

    pool = {
        (a + b).lower()
        for a, b in product(cfg["starts"], cfg["ends"])
        if len(a + b) == length and (a + b).isalpha()
    }

    pool |= {
        (b + a).lower()
        for a, b in product(cfg["starts"], cfg["ends"])
        if len(a + b) == length and (a + b).isalpha()
    }

    if not pool:
        onset = ["lu", "mi", "ve", "za", "no", "ae", "re", "ka", "so", "el"]
        coda = ["ra", "io", "en", "is", "on", "el", "or", "a", "ix"]
        pool = {
            (a + b).lower()
            for a, b in product(onset, coda)
            if len(a + b) == length and (a + b).isalpha()
        }

    ranked = sorted(pool, key=lambda n: (_score(n), _rng.random()), reverse=True)
    chosen = ranked[:max(amount * 3, amount)]
    _rng.shuffle(chosen)

    return [n.capitalize() for n in chosen[:amount]]
