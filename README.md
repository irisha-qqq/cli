# habit-cli — трекер привычек

Консольная утилита для фильтрации, анализа и статистики привычек.
Итоговый проект 1 семестра.

**Автор:** Кобзуненко Ирина
**Группа:** ИТ-6
**Репозиторий:**https://github.com/irisha-qqq/cli.git

## Описание

Программа обрабатывает список привычек из JSON-файла. Для каждой привычки
хранятся название, категория, текущая серия дней подряд, отметка о выполнении
сегодня и счётчики выполненных дней за период.

Три режима работы:

- `process` — фильтрация привычек по серии, категории и выполнению сегодня;
- `analyze` — группировка привычек по категориям;
- `stats` — сводная статистика: средняя серия, процент выполнения, сколько выполнено сегодня.

## Структура проекта

```
cli/
├── main.py                          # CLI-точка входа
├── data/
│   ├── input.json                   # пример входных данных
│   ├── output.json                  # результат работы (в .gitignore)
│   └── app.log                      # журнал (в .gitignore)
├── src/habit_cli/
│   ├── __init__.py                  # реэкспорт и __version__
│   ├── logger.py                    # настройка логирования
│   ├── storage.py                   # чтение и запись JSON
│   ├── factories/transformers.py    # фабрики-замыкания (фильтры)
│   ├── decorators/tools.py          # декораторы
│   ├── analyzers/analyzer.py        # класс HabitTracker
│   └── pipeline/processor.py        # класс HabitPipeline
├── tests/                           # юнит-тесты pytest
├── profiling/                       # скрипты cProfile и timeit
└── examples/demo_usage.sh           # примеры запуска
```

## Формат входного файла

Файл `data/input.json` — список объектов со следующими полями:

| Поле | Тип | Значение |
|---|---|---|
| name | str | название привычки |
| category | str | категория |
| streak | int | текущая серия дней подряд |
| done_today | bool | выполнена ли сегодня |
| days_done | int | сколько дней выполнено за период |
| days_total | int | всего дней в периоде |

Пример содержимого:

```json
[
  {"name": "Зарядка", "category": "здоровье", "streak": 5, "done_today": true, "days_done": 12, "days_total": 14},
  {"name": "Чтение", "category": "саморазвитие", "streak": 3, "done_today": false, "days_done": 8, "days_total": 14}
]
```

## Аргументы CLI

| Аргумент | Обязательный | Описание |
|---|---|---|
| `-i`, `--input` | да | путь к входному JSON |
| `--mode` | да | режим: `process`, `analyze`, `stats` |
| `-o`, `--output` | для режима process | путь к выходному JSON |
| `--min-streak` | нет | минимальная серия дней, влияет на результат |
| `--category` | нет | категория привычек, влияет на результат |
| `--done` | нет | оставить только выполненные сегодня |
| `-v`, `--verbose` | нет | показывать DEBUG-сообщения в консоли |
| `-h`, `--help` | нет | справка |

Коды выхода: `0` — успех, `1` — файл не найден, `2` — невалидные данные или
аргументы, `3` — пустые входные данные.

## Примеры запуска

```bash
# 1. Фильтрация: серия не меньше 5 и категория "здоровье"
python main.py -i data/input.json --mode process --min-streak 5 --category здоровье -o data/output.json

# 2. Фильтрация: только выполненные сегодня
python main.py -i data/input.json --mode process --done -o data/output.json

# 3. Анализ по категориям
python main.py -i data/input.json --mode analyze

# 4. Статистика с подробными логами
python main.py -i data/input.json --mode stats -v

# 5. Справка
python main.py --help
```

Пример вывода режима `stats`:

```
[2026-12-19 14:03:22] [INFO] Загружено привычек: 8
[2026-12-19 14:03:22] [INFO] Всего: 8 | средняя серия: 3.62 | выполнение: 67.0% | сегодня: 5
```

## Логирование

Логи пишутся одновременно в консоль и в файл `data/app.log` (режим дозаписи `a`,
ротация: 5 файлов по 1 МБ). Формат: `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

Уровни:

- `DEBUG` — шаги конвейера и время выполнения функций;
- `INFO` — загрузка, сохранение, результаты;
- `WARNING` — пустые данные и повторные попытки;
- `ERROR` — ошибки файла и формата данных.

Без флага `-v` в консоли видны INFO и выше, с `-v` — также DEBUG.
Настройка: `src/habit_cli/logger.py`, функция `setup_logging()`.

## Тестирование

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Покрытие кода

```bash
coverage run -m pytest tests/ -q
coverage report
coverage html
```

HTML-отчёт открывается в браузере: `htmlcov/index.html`.

## Профилирование

```bash
python profiling/profile_cprofile.py
python profiling/profile_timeit.py
```

Результаты замеров и анализ — в файле `REPORT.md`.