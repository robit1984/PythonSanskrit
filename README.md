# PythonSanskrit

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2AABEE.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea043.svg)](LICENSE)
[![Python Tests](https://github.com/robit1984/PythonSanskrit/actions/workflows/tests.yml/badge.svg)](https://github.com/robit1984/PythonSanskrit/actions/workflows/tests.yml)

**Русский** | [English](#english)

---

**PythonSanskrit** — открытая деловая Python-библиотека и транспайлер-DSL от экосистемы [SINED](https://ai-startup.pro) (в духе подхода Нексуса: строгая структура, понятная грамматика на основе санскрита, безопасная песочница и готовый пример Telegram-бота).

Архитектурный конвейер: **лексер (Unicode / Devanagari) → парсер (AST) → транспайлер в Python 3 → выполнение / изолированная песочница**.  
Библиотека работает исключительно на стандартной библиотеке Python 3.10+ и не требует внешних runtime-зависимостей.

---

## Код, которому 2500 лет: Панини, Пингала и тайна формального языка

Задолго до первых вычислительных машин, в живом языке древней Индии, уже работали идеи, на которых сегодня стоит программирование: строгие правила подстановки, рекурсия, двоичный перебор и ноль. Это не легенда о потерянных технологиях, а тексты, которые можно прочитать и проверить. Ниже — три главы этой истории и два примера, которые запускаются прямо на PythonSanskrit.

### Панини и «Аштадхьяи» (~IV–V в. до н. э.)

Грамматист Панини описал санскрит примерно в **3 959 кратких сутрах** — сжатых правилах, где каждое слово на счету. Одни сутры задают подстановку в зависимости от окружения, другие — метаправила о том, как применять сами правила, а третьи ссылаются на уже выведенное, выстраивая рекурсию. Порядок применения строг: частное правило имеет приоритет над общим, а контекст передаётся от сутры к сутре.

Поэтому современные лингвисты и информатики видят в «Аштадхьяи» первую известную формальную грамматику. Способ, которым сегодня записывают синтаксис языков программирования, — **нотация Бэкуса — Наура (BNF)** — устроен поразительно похоже: символ определяется через другие символы и правила замены. Это сходство иногда называют *Panini–Backus Form*. Сутра работает почти как правило компилятора: найти образец и подставить результат.

Живой пример — [`examples/panini_sandhi.pai`](examples/panini_sandhi.pai): небольшой движок **сандхи**, слияния гласных на стыке слов (`महा + इन्द्र → महेन्द्र`, `सूर्य + उदय → सूर्योदय`, `हिम + आलय → हिमालय`).

### Пингала и «Чхандахшастра» (~III–II в. до н. э.)

Пингала изучал не грамматику, а ритм стиха. Слоги делятся на короткие — ***лагху*** (ल) и долгие — ***гуру*** (ग). Перебирая все сочетания этих двух длительностей, он описал размеры так, что два вида слогов ведут себя как два знака, **0** и **1**. Здесь же появляются приёмы двоичного счёта и комбинаторика: сколько всего существует ритмов заданной длины.

Ответ на этот вопрос традиция записала в виде **«горы Меру»** (*меру-прастара*): каждое число равно сумме двух чисел над ним, а строка показывает, сколько ритмов данной длины содержат 0, 1, 2… долгих слогов. В Европе эту таблицу позже назвали треугольником Паскаля — спустя многие столетия.

Живой пример — [`examples/pingala_binary.pai`](examples/pingala_binary.pai): таблица «число → двоичный ритм → метрика» для чисел 0..7 и первые шесть строк «горы Меру».

### Арьябхата, Брахмагупта и шунья

Позже индийские математики сделали следующий шаг. **Арьябхата** (V–VI вв.) пользовался позиционной десятичной записью, где значение цифры зависит от её места. **Брахмагупта** (VII в.) сформулировал правила действий с нулём — **शून्य** (*шунья*, «пустота»). Отсюда через арабских учёных позиционная система и ноль пришли в мировую математику, а затем и в вычислительную технику. Слово **शून्यम्** живёт и в PythonSanskrit: это ключевое слово для пустого значения `None`.

### Замкнутый круг

Когда вы пишете `यदि`, `पुनः` или `कार्यम्`, вы пользуетесь языком, в котором формальная строгость появилась за две с половиной тысячи лет до кремния. PythonSanskrit не утверждает, что древние писали программы, — но он позволяет увидеть, как близко их мысль о правилах, ритме и числе подошла к тому, что мы сегодня называем алгоритмом. Так замыкается круг между древней алгоритмической поэзией и Python 3.

Оба примера можно запустить в браузере, в [веб-плейграунде](docs/index.html), или из командной строки: `python-sanskrit run examples/pingala_binary.pai`.

---

## Ключевые возможности (v3.2)

- **Строгий компиляторный пайплайн:** предсказуемая грамматика, явные сообщения об ошибках с номерами строк и колонок (`LexerError`, `ParserError`), полная обратная совместимость с синтаксисом v1 и v2.
- **Полный набор языковых конструкций:** присваивание (`भवतु`, `अस्मि`), вывод (`अस्ति`), ветвления (`यदि` / `अन्यथायदि` / `अन्यथा`), циклы (`पुनः`, `पुनःपर्यन्तम्`, `प्रत्येकम् ... अन्तः`), функции (`कार्यम्`, `प्रत्यावर्तय`), импорты Python-модулей (`आनय`, `ततः ... आनय`), коллекции, методы, арифметика и логика (`च`, `वा`, `न`).
- **Безопасная песочница (`sandbox.py`):** изолированное выполнение пользовательских сниппетов с запретом импортов, доступа к dunder-атрибутам и операций с файловой системой.
- **Готовый Telegram-бот на санскрите:** [`examples/telegram_bot.pai`](examples/telegram_bot.pai) — рабочий long-polling бот на чистом Telegram Bot API, который принимает санскритский код через команду `/run` и безопасно исполняет его в песочнице.
- **Python API и CLI:** библиотеку можно встраивать в собственные Python-сервисы (`transpile`, `run_safe`) или запускать из командной строки через `python-sanskrit`.

---

## Таблица ключевых слов санскрита

| Конструкция | Санскрит (Деванагари) | Транслитерация | Python |
|---|---|---|---|
| Вывод | `अस्ति <выражение>` | *asti* | `print(...)` |
| Присваивание | `भवतु x = ...` (или `अस्मि`) | *bhavatu* / *asmi* | `x = ...` |
| Если / иначе если / иначе | `यदि` / `अन्यथायदि` / `अन्यथा` | *yadi / anyathāyadi / anyathā* | `if / elif / else` |
| Цикл `while` | `पुनः (усл.) { ... }` | *punaḥ* | `while ...:` |
| Цикл по диапазону | `पुनःपर्यन्तम् (i = 1, 5) { ... }` | *punaḥparyantam* | `for i in range(1, 5):` |
| Цикл по коллекции | `प्रत्येकम् x अन्तः xs { ... }` | *pratyekam ... antaḥ* | `for x in xs:` |
| Функция / возврат | `कार्यम् f(a) { प्रत्यावर्तय a }` | *kāryam / pratyāvartaya* | `def f(a): return a` |
| Импорт модуля | `आनय math यथा m` | *ānaya / yathā* | `import math as m` |
| Импорт из модуля | `ततः mod आनय fn` | *tataḥ ... ānaya* | `from mod import fn` |
| Управление циклом | `विरामः` / `अनुवर्तय` | *virāmaḥ / anuvartaya* | `break / continue` |
| Логические операторы | `च` / `वा` / `न` | *ca / vā / na* | `and / or / not` |
| Константы | `सत्यम्` / `असत्यम्` / `शून्यम्` | *satyam / asatyam / śūnyam* | `True / False / None` |
| Сравнения | `समम्`, `असमम्`, `अधिकम्`, `न्यूनम्`, `अधिकसमम्`, `न्यूनसमम्` | *samam, asamam, ...* | `==, !=, >, <, >=, <=` |

Полная спецификация грамматики: [`docs/grammar.md`](docs/grammar.md).

---

## Быстрый старт

### 1. Установка

```bash
git clone https://github.com/robit1984/PythonSanskrit.git
cd PythonSanskrit
pip install -e .
```

Для разработки и запуска тестов:

```bash
pip install -e ".[dev]"
```

### 2. Запуск скрипта и транспайлинг

```bash
# Выполнить скрипт на санскрите
python-sanskrit run examples/hello.pai
python-sanskrit run examples/fibonacci.pai

# Посмотреть сгенерированный Python 3 код
python-sanskrit transpile examples/basics_v2.pai

# Вывести справочник ключевых слов
python-sanskrit keywords
```

Использование как Python-библиотеки:

```python
from python_sanskrit import transpile, run_safe

code = "भवतु total = 6 * 7\nअस्ति total"
py_code = transpile(code)
result = run_safe(code)
print(result.stdout.strip())  # 42
```

### 3. Запуск Telegram-бота (`examples/telegram_bot.pai`)

1. Создайте бота через `@BotFather` в Telegram и получите токен.
2. Скопируйте файл конфигурации окружения и укажите токен:
   ```bash
   cp .env.example .env
   # Укажите внутри .env: TELEGRAM_BOT_TOKEN=your_real_token
   ```
3. Запустите бота:
   ```bash
   python-sanskrit bot examples/telegram_bot.pai
   ```

Доступные команды бота: `/start`, `/help`, `/keywords`, `/about`, `/run <код на санскрите>`.

### 4. Запуск тестов

```bash
pytest -v
```

---

## Что нового в v3.2

### Латинская запись ключевых слов и конвертер `fmt`

Ключевые слова можно писать латиницей: ASCII-транслитерацией (`asti`, `bhavatu`, `yadi`, `punah`, `karyam`) или IAST с диакритикой (`punaḥ`, `kāryam`, `śūnyam`). Деванагари и латиницу можно смешивать в одном файле. Латинские написания становятся зарезервированными словами, поэтому не используйте их как имена переменных.

```pai
bhavatu x = 5
yadi (x adhikam 0) {
    asti "x положительно"
}
```

Конвертер переписывает только ключевые слова; строки в кавычках и комментарии не меняются:

```bash
python-sanskrit fmt program.pai --to-latin          # вывести латинскую версию
python-sanskrit fmt program.pai --to-devanagari     # вывести версию на деванагари
python-sanskrit fmt program.pai --to-latin --in-place   # переписать сам файл
```

Из Python: `from python_sanskrit import convert_script`, затем `convert_script(source, "latin")` или `convert_script(source, "devanagari")`.

### Интерактивный REPL

```bash
python-sanskrit repl
```

```text
pai> bhavatu x = 6
pai> x * 7
42
pai> यदि (x अधिकम् 2) {
...      अस्ति "да"
...  }
да
pai> :py
pai> :exit
```

Переменные и функции сохраняются между строками. Код выполняется в том же ограниченном окружении, что и песочница: импорты и служебные `__`-атрибуты запрещены. Команды: `:help`, `:py` (Python последнего ввода), `:keywords`, `:reset`, `:exit` / `:quit`.

### Построчный разбор `explain`

```bash
python-sanskrit explain examples/fibonacci.pai
```

```text
   | .pai                                  | Python
---+---------------------------------------+-------
 2 | कार्यम् fib(n) {                        | def fib(n):
 3 |     यदि (n न्यूनसमम् 1) {                | if (n <= 1):
 4 |         प्रत्यावर्तय n                   | return n
```

### Веб-плейграунд

Статическая страница [`docs/index.html`](docs/index.html) запускает PythonSanskrit прямо в браузере через Pyodide. В ней есть готовые примеры, экранная клавиатура ключевых слов на деванагари, переключение «Деванагари ↔ Латиница» и две панели: сгенерированный Python и вывод программы.

Чтобы опубликовать её на GitHub Pages: **Settings → Pages → Build and deployment → Deploy from a branch**, ветка `main`, папка `/docs`. После публикации страница будет доступна по адресу `https://robit1984.github.io/PythonSanskrit/`. Для загрузки Pyodide нужен интернет. Локально страницу можно открыть через `python -m http.server` из корня репозитория.

---

## Дружелюбные ошибки (v3.1)

Ошибки лексера и парсера показывают строку и столбец, саму строку кода с указателем `^` и подсказку, если в ключевом слове опечатка (по Деванагари и по латинской транслитерации). CLI печатает ошибку без Python traceback и завершается с кодом `1`.

```text
$ python-sanskrit run bad.pai
ParserError: Неожиданный токен PRINT ('अस्ति')
  --> bad.pai, line 3, col 5
   |
 3 |     अस्ति "da"
   |     ^
Hint (line 2): did you mean 'यदि' (yadi)?
```

Классы `LexerError` и `ParserError` остаются прежними и наследуют общий `SanskritSyntaxError` (подкласс `SyntaxError`). Подсказку можно получить и из Python: `suggest_keyword("yady")` → `"यदि"`.

## Подсветка синтаксиса в VS Code и Cursor

В папке [`editors/vscode/`](editors/vscode/) лежит готовое расширение: подсветка всех ключевых слов санскрита, строк, чисел, комментариев `#` и автозакрытие скобок. Чтобы подключить его, скопируйте папку в `~/.vscode/extensions/` или `~/.cursor/extensions/` и перезапустите редактор (подробно в [`editors/vscode/README.md`](editors/vscode/README.md)).

---

## Структура проекта

```text
PythonSanskrit/
├── .github/workflows/tests.yml     # CI-проверка на Python 3.10–3.13
├── docs/grammar.md                 # Спецификация грамматики DSL
├── docs/index.html                 # Веб-плейграунд для GitHub Pages (Pyodide)
├── examples/
│   ├── hello.pai                   # Базовый пример (совместимость v1)
│   ├── basics_v2.pai               # Условия, циклы, функции
│   ├── fibonacci.pai               # Рекурсивный расчёт Фибоначчи
│   ├── pingala_binary.pai          # Двоичный ритм Пингалы и «гора Меру»
│   ├── panini_sandhi.pai           # Правила сандхи Панини как подстановки
│   └── telegram_bot.pai            # Рабочий Telegram-бот на санскрите
├── src/python_sanskrit/
│   ├── __init__.py                 # Публичный API библиотеки
│   ├── tokens.py                   # Токены и словарь ключевых слов
│   ├── lexer.py                    # Unicode/Devanagari-лексер
│   ├── ast_nodes.py                # Узлы абстрактного синтаксического дерева
│   ├── parser.py                   # Рекурсивный парсер
│   ├── transpiler.py               # Генератор кода Python 3
│   ├── diagnostics.py              # Дружелюбные ошибки и подсказки опечаток
│   ├── script_convert.py           # Конвертер деванагари ↔ латиница (v3.2)
│   ├── explain.py                  # Построчный разбор .pai → Python (v3.2)
│   ├── repl.py                     # Интерактивная оболочка REPL (v3.2)
│   ├── sandbox.py                  # Изолированная песочница выполнения
│   ├── telegram_runtime.py         # Zero-dependency рантайм Telegram Bot API
│   └── cli.py                      # Интерфейс командной строки
├── editors/vscode/                # Подсветка .pai для VS Code и Cursor
├── tests/                          # Модульные и интеграционные тесты (pytest)
├── .env.example                    # Шаблон переменных окружения
├── LICENSE                         # Лицензия MIT
├── THIRD_PARTY_LICENSES.txt        # Сводка лицензий зависимостей
└── pyproject.toml                  # Метаданные пакета
```

---

## Лицензия и экосистема

Проект `PythonSanskrit` распространяется под открытой лицензией **MIT** (см. [`LICENSE`](LICENSE) и [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt)).

Библиотека развивается в рамках экосистемы **[SINED](https://ai-startup.pro)** как самостоятельный открытый проект.

---

<a id="english"></a>

## English

**PythonSanskrit** is an open-source business-grade Python library and Sanskrit-based transpiler DSL from the [SINED](https://ai-startup.pro) ecosystem (built in the spirit of the Nexus approach: strict structure, clear Sanskrit-derived grammar, an isolated execution sandbox, and a working Telegram bot example).

Pipeline: **Lexer (Unicode / Devanagari) → Parser (AST) → Python 3 Transpiler → Execution / Safe Sandbox**.  
Zero external runtime dependencies — runs purely on the Python 3.10+ standard library.

### Code Written 2,500 Years Ago: Pāṇini, Piṅgala, and the Formal Language Mystery

Long before the first computing machines, the living Sanskrit language of ancient India already carried ideas that programming rests on today: strict substitution rules, recursion, binary enumeration and zero. This is not a legend about lost technology, but a set of texts that can be read and checked.

**Pāṇini and the Aṣṭādhyāyī (~4th–5th century BCE).** Pāṇini described Sanskrit in about **3,959 short sūtras**. Some rules substitute sounds depending on context, others are meta-rules about how the rules themselves apply, and others refer back to results already derived, forming recursion. Modern scholars see in this the earliest known formal grammar. **Backus–Naur form (BNF)**, used to describe the syntax of programming languages, is strikingly similar: a symbol is defined through other symbols and replacement rules. This resemblance is sometimes called *Panini–Backus Form*. Try [`examples/panini_sandhi.pai`](examples/panini_sandhi.pai), a small engine of vowel **sandhi** (`महा + इन्द्र → महेन्द्र`, `सूर्य + उदय → सूर्योदय`, `हिम + आलय → हिमालय`) where a linguistic rule works like a compiler substitution.

**Piṅgala and the Chandaḥśāstra (~3rd–2nd century BCE).** Piṅgala studied poetic metre. Syllables are short, ***laghu*** (ल), or long, ***guru*** (ग). By enumerating every combination of the two, he described metres in a way where the two syllable lengths behave like **0** and **1**, together with binary counting and combinatorics. The tradition arranged the counts as **Mount Meru** (*meru-prastāra*): each number is the sum of the two above it, and each row tells how many metres of a given length contain 0, 1, 2… long syllables — the table Europe later called Pascal's triangle. Try [`examples/pingala_binary.pai`](examples/pingala_binary.pai): a table “number → binary rhythm → metre” for 0..7 and the first six rows of Mount Meru.

**Āryabhaṭa, Brahmagupta and śūnya.** **Āryabhaṭa** (5th–6th century CE) used decimal place-value notation, and **Brahmagupta** (7th century CE) stated the rules of arithmetic with zero, **शून्य** (*śūnya*, “emptiness”). Through Arabic scholars, place value and zero reached world mathematics and later computing. The word **शून्यम्** is also a PythonSanskrit keyword: it stands for `None`.

When you write `यदि`, `पुनः` or `कार्यम्`, you are not merely translating keywords. You are closing a circle two and a half thousand years long, between ancient algorithmic poetry and Python 3.

### Highlights (v3.2)

- **Strict compiler pipeline:** clean AST, line/column diagnostics (`LexerError`, `ParserError`), backward-compatible with v1/v2 `.pai` scripts.
- **Full language surface:** variables (`भवतु`, `अस्मि`), output (`अस्ति`), conditionals (`यदि` / `अन्यथायदि` / `अन्यथा`), loops (`पुनः`, `पुनःपर्यन्तम्`, `प्रत्येकम् ... अन्तः`), functions (`कार्यम्`, `प्रत्यावर्तय`), Python imports (`आनय`, `ततः ... आनय`), collections, arithmetic, and boolean logic (`च`, `वा`, `न`).
- **Safe execution sandbox (`sandbox.py`):** restricts imports, dunder attribute access, and filesystem operations when evaluating untrusted user code.
- **Telegram bot in Sanskrit:** [`examples/telegram_bot.pai`](examples/telegram_bot.pai) implements a zero-dependency long-polling Telegram bot with `/run` sandbox execution.

### Quick Start

```bash
git clone https://github.com/robit1984/PythonSanskrit.git
cd PythonSanskrit
pip install -e ".[dev]"

# Run a .pai script
python-sanskrit run examples/fibonacci.pai

# Inspect transpiled Python 3 code
python-sanskrit transpile examples/basics_v2.pai

# Run tests
pytest -v
```

### Running the Telegram Bot

```bash
cp .env.example .env
# Set TELEGRAM_BOT_TOKEN=<your_bot_token> in .env
python-sanskrit bot examples/telegram_bot.pai
```

### What's new in v3.2

- **Latin keywords.** Keywords can be written in ASCII transliteration (`asti`, `bhavatu`, `yadi`, `punah`, `karyam`) or IAST with diacritics (`punaḥ`, `kāryam`, `śūnyam`). Latin spellings are reserved words.
- **`fmt` converter.** `python-sanskrit fmt file.pai --to-latin | --to-devanagari [--in-place]` rewrites keyword spellings only; strings and comments stay unchanged. Python API: `convert_script(source, target)`.
- **REPL.** `python-sanskrit repl` keeps variables between lines, accepts Devanagari and Latin, and supports `:help`, `:py`, `:keywords`, `:reset`, `:exit`.
- **`explain`.** `python-sanskrit explain file.pai` prints each source line next to the Python generated from it.
- **Web playground.** [`docs/index.html`](docs/index.html) runs PythonSanskrit in the browser with Pyodide. Enable GitHub Pages from branch `main`, folder `/docs`.

### Friendly diagnostics (v3.1)

Lexer and parser errors show the line and column, the offending source line with a `^` caret, and a `Hint: did you mean ...?` for misspelled keywords (Devanagari or Latin transliteration). The CLI prints them without a Python traceback and exits with code `1`.

```text
ParserError: Неожиданный токен EOF (None)
  --> bad.pai, line 3, col 1
Hint (line 2): did you mean 'यदि' (yadi)?
```

### VS Code / Cursor syntax highlighting

Copy [`editors/vscode/`](editors/vscode/) into `~/.vscode/extensions/` or `~/.cursor/extensions/` and restart the editor to get `.pai` highlighting.

### License & Ecosystem

`PythonSanskrit` is released as an independent open-source project under the **MIT License** (see [`LICENSE`](LICENSE) and [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt)), developed within the **[SINED](https://ai-startup.pro)** ecosystem.
