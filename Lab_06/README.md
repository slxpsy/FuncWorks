# Лабораторна робота №6

## Замикання та декоратори як HOF

Варіант 12 присвячено кешуванню конвертації даних. Замикання `make_converter` зберігає параметри перетворення, а `cached(ttl=...)` запам’ятовує результат чистої функції. Декоратор `count_calls` показує кількість звернень, а `cache_invalidate` дозволяє видалити вибрані записи.

## Структура проєкту

```text
Lab_06/
├── closures.py
├── decorators.py
├── main.py
├── mypy.ini
├── pyproject.toml
├── pytest.ini
├── README.md
├── requirements.txt
├── report/
│   ├── lab6.pdf
│   └── screenshots/
└── tests/
    └── test_lab06.py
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

## Реалізація

`make_counter` зберігає стан через `nonlocal`, `make_converter` утримує коефіцієнт і зсув. `timed`, `retries` і `cached` є параметризованими декораторами з `ParamSpec`, `TypeVar` та `functools.wraps`. Годинник, функція очікування, логер і джерело джиттера можна передати ззовні, тому перевірки не залежать від реального часу. Кеш підтримує TTL, повне очищення та інвалідацію за предикатом. Усі тести використовують контрольовані залежності та не виконують реальних затримок.
