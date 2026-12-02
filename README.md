# Конвертер и валидатор температурных датчиков

## Назначение

Программа на Python 3 (только стандартная библиотека) валидирует и конвертирует
показания температурных датчиков. На вход подаётся многострочный текст, каждая
строка: `sensor_id,value,unit`, где `sensor_id` — `S` + три цифры (например,
`S042`), `value` — число, `unit` — `C` или `F`. Для каждой строки печатается
одна строка отчёта, в конце — сводка.

## Как запустить

Требуется Python 3 (только стандартная библиотека).

### 1. Из stdin (конвейер)

```bash
python src/main.py < input.txt
```

### 2. С файлом в аргументе

```bash
python src/main.py input.txt
```

### 3. Интерактивный ввод с клавиатуры

```bash
python src/main.py --interactive
# или
python src/main.py -i
```

Вводите строки по одной (`sensor_id,value,unit`). Завершите ввод пустой
строкой, командой `exit`/`quit` или EOF (Ctrl+D в Unix, Ctrl+Z в Windows).

Без аргументов, если stdin — терминал, программа тоже переходит в
интерактивный режим.

### 4. Графический интерфейс (tkinter)

```bash
python src/main.py --gui
# или
python src/main.py -g
```

Откроется окно с полем ввода и кнопкой «Конвертировать».

## Пример ввода и вывода

Вход (`input.txt`):

```
S001,23.5,C
S002,100,F

BAD,10,C
S003,abc,C
S004,50,K
S005,-300,C
S006,2000,C
S007,-273.15,C
S008,1000,C
```

Выход:

```
S001: 23.50 C
S002: 37.78 C
ERROR: invalid sensor_id
ERROR: value not a number
ERROR: unknown unit
ERROR: out of range
ERROR: out of range
S007: -273.15 C
S008: 1000.00 C
Total: 9, OK: 4, Errors: 5
```

## Как запустить тесты

Установить dev-зависимости и запустить тесты:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Тесты написаны на `unittest` и запускаются через `pytest` (также работает
`python -m unittest discover -s tests`).

## Непрерывная интеграция (GitHub Actions)

Workflow `.github/workflows/ci.yml` запускается на push в `main` и на pull
request и выполняет этапы от дешёвого к дорогому:

1. **Секреты** — `gitleaks` (полная история, свой конфиг `.gitleaks.toml`).
2. **Линт и формат** — `ruff check . && ruff format --check .`.
3. **Тесты** — `pytest -q`.

Локально те же проверки:

```bash
ruff check . && ruff format --check .
python -m pytest -q
```

## Структура проекта

```
students/<ФамилияИО>/p1/
├── README.md
├── src/main.py
├── src/__init__.py
├── tests/test_main.py
├── docs/design.md
└── .gitignore
```
