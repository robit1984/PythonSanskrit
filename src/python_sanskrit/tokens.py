"""Token definitions and Sanskrit keyword mapping for PythonSanskrit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Token:
    type: str
    value: Any
    line: int
    column: int

    def __repr__(self) -> str:
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.column})"


# Ordered by descending length when matched by the lexer so longer keywords
# (e.g. पुनःपर्यन्तम् vs पुनः, अन्यथायदि vs अन्यथा) are always matched first.
KEYWORDS: dict[str, str] = {
    # Multi-word / long keywords
    "इति उद्घोषय": "PRINT_END",
    "पुनःपर्यन्तम्": "FOR",
    "प्रत्यावर्तय": "RETURN",
    "अन्यथायदि": "ELIF",
    "अधिकसमम्": "GTE",
    "न्यूनसमम्": "LTE",
    "प्रत्येकम्": "FOREACH",
    "अनुवर्तय": "CONTINUE",
    # Core statements
    "अस्ति": "PRINT",
    "भवतु": "ASSIGN",
    "अस्मि": "ASSIGN",  # Legacy v1/v2 alias kept for backwards compatibility
    "कार्यम्": "DEF",
    "अन्यथा": "ELSE",
    "अधिकम्": "GT",
    "न्यूनम्": "LT",
    "असमम्": "NEQ",
    "असत्यम्": "FALSE",
    "शून्यम्": "NONE",
    "विरामः": "BREAK",
    "सत्यम्": "TRUE",
    "यदि": "IF",
    "पुनः": "WHILE",
    "समम्": "EQ",
    "आनय": "IMPORT",
    "ततः": "FROM",
    "यथा": "AS",
    "अन्तः": "IN",
    # Logical operators
    "च": "AND",
    "वा": "OR",
    "न": "NOT",
}

KEYWORD_REFERENCE: list[tuple[str, str, str, str]] = [
    ("अस्ति", "asti", "print(...)", "Вывод значения (поддерживается и v2-форма с «इति उद्घोषय»)"),
    ("भवतु / अस्मि", "bhavatu / asmi", "x = ...", "Присваивание переменной (भवतु — рекомендуемая, अस्मि — совместимость с v1/v2)"),
    ("यदि", "yadi", "if", "Условие «если»"),
    ("अन्यथायदि", "anyathāyadi", "elif", "Условие «иначе если»"),
    ("अन्यथा", "anyathā", "else", "Ветка «иначе»"),
    ("पुनः", "punaḥ", "while", "Цикл с условием"),
    ("पुनःपर्यन्तम्", "punaḥparyantam", "for i in range(a, b)", "Цикл по диапазону чисел"),
    ("प्रत्येकम् ... अन्तः", "pratyekam ... antaḥ", "for item in seq", "Цикл по элементам коллекции"),
    ("कार्यम्", "kāryam", "def", "Объявление функции"),
    ("प्रत्यावर्तय", "pratyāvartaya", "return", "Возврат значения из функции"),
    ("आनय / यथा", "ānaya / yathā", "import ... as ...", "Подключение Python-модуля"),
    ("ततः ... आनय", "tataḥ ... ānaya", "from ... import ...", "Импорт конкретных имён из модуля"),
    ("विरामः / अनुवर्तय", "virāmaḥ / anuvartaya", "break / continue", "Выход из цикла / следующая итерация"),
    ("सत्यम् / असत्यम् / शून्यम्", "satyam / asatyam / śūnyam", "True / False / None", "Логические константы и пустое значение"),
    ("समम् / असमम्", "samam / asamam", "== / !=", "Сравнение на равенство / неравенство"),
    ("अधिकम् / न्यूनम्", "adhikam / nyūnam", "> / <", "Больше / меньше"),
    ("अधिकसमम् / न्यूनसमम्", "adhikasamam / nyūnasamam", ">= / <=", "Больше или равно / меньше или равно"),
    ("च / वा / न", "ca / vā / na", "and / or / not", "Логические операторы"),
]


# --- v3.2: Latin transliteration aliases (ASCII and IAST) ---------------------
# Canonical ASCII spelling written by `fmt --to-latin` for every Devanagari keyword.
LATIN_CANONICAL: dict[str, str] = {
    "इति उद्घोषय": "iti udghoshaya",
    "पुनःपर्यन्तम्": "punahparyantam",
    "प्रत्यावर्तय": "pratyavartaya",
    "अन्यथायदि": "anyathayadi",
    "अधिकसमम्": "adhikasamam",
    "न्यूनसमम्": "nyunasamam",
    "प्रत्येकम्": "pratyekam",
    "अनुवर्तय": "anuvartaya",
    "अस्ति": "asti",
    "भवतु": "bhavatu",
    "अस्मि": "asmi",
    "कार्यम्": "karyam",
    "अन्यथा": "anyatha",
    "अधिकम्": "adhikam",
    "न्यूनम्": "nyunam",
    "असमम्": "asamam",
    "असत्यम्": "asatyam",
    "शून्यम्": "shunyam",
    "विरामः": "viramah",
    "सत्यम्": "satyam",
    "यदि": "yadi",
    "पुनः": "punah",
    "समम्": "samam",
    "आनय": "anaya",
    "ततः": "tatah",
    "यथा": "yatha",
    "अन्तः": "antah",
    "च": "cha",
    "वा": "va",
    "न": "na",
}

# Every accepted Latin spelling -> canonical Devanagari keyword.
# Includes ASCII forms, IAST forms with diacritics and common variants.
LATIN_ALIASES: dict[str, str] = {latin: dev for dev, latin in LATIN_CANONICAL.items()}
LATIN_ALIASES.update({
    # IAST
    "iti udghoṣaya": "इति उद्घोषय",
    "punaḥparyantam": "पुनःपर्यन्तम्",
    "pratyāvartaya": "प्रत्यावर्तय",
    "anyathāyadi": "अन्यथायदि",
    "anyathā": "अन्यथा",
    "nyūnasamam": "न्यूनसमम्",
    "kāryam": "कार्यम्",
    "nyūnam": "न्यूनम्",
    "śūnyam": "शून्यम्",
    "virāmaḥ": "विरामः",
    "punaḥ": "पुनः",
    "ānaya": "आनय",
    "tataḥ": "ततः",
    "yathā": "यथा",
    "antaḥ": "अन्तः",
    "vā": "वा",
    # Common ASCII variants
    "ca": "च",
    "punaH": "पुनः",
    "punaHparyantam": "पुनःपर्यन्तम्",
    "viramaH": "विरामः",
    "tataH": "ततः",
    "antaH": "अन्तः",
    "sunyam": "शून्यम्",
    "shuunyam": "शून्यम्",
    "kaaryam": "कार्यम्",
    "aanaya": "आनय",
})

# Preferred Devanagari spelling for every token type (used by the converter).
TOKEN_TYPE_TO_DEVANAGARI: dict[str, str] = {}
for _kw, _tt in KEYWORDS.items():
    TOKEN_TYPE_TO_DEVANAGARI.setdefault(_tt, _kw)
