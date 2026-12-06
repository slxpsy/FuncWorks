# Лабораторна робота №7

## Функціональні конвеєри та порівняння

Варіант 12 присвячено рейтингу навчальних онлайн-курсів. Рішення нормалізує назви, відбирає записи за мінімальним рейтингом, сортує за рейтингом і популярністю, а потім повертає Top-N. Поліморфна `load_courses` приймає JSON або CSV, `Path`, текстовий потік і готові списки чи кортежі.

## Структура проєкту

```text
Lab_07/
├── core.py
├── loaders.py
├── main.py
├── models.py
├── mypy.ini
├── pyproject.toml
├── pytest.ini
├── README.md
├── requirements.txt
├── report/
│   ├── lab7.pdf
│   └── screenshots/
└── tests/
    └── test_lab07.py
```

## Запуск

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
mypy
python main.py
```

## Рейтинг курсів

`pipeline` послідовно застосовує функції за допомогою `functools.reduce`. `partial` задає поріг рейтингу та розмір Top-N. `itemgetter`, `attrgetter` і `methodcaller` використовуються для доступу до полів та нормалізації. `CourseRank` задає порядок: рейтинг за спаданням, кількість студентів за спаданням, назва за абеткою. `load_courses` реалізовано через `singledispatch`; завантажувач перевіряє поля й допустимі діапазони рейтингу, ціни та кількості студентів.
