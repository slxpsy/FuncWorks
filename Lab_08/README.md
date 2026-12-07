# Лабораторна робота №8

## Алгебраїчні типи даних 

Варіант 12 моделює дерево меню застосунку. Незмінні узагальнені типи `Action`, `Submenu` і `Separator` утворюють рекурсивний `MenuItem`. Доступ до дій визначається ролями користувачів типу `Literal`.

## Структура проєкту

```text
Lab_08/
├── main.py
├── menu.py
├── model.py
├── mypy.ini
├── pyproject.toml
├── pytest.ini
├── README.md
├── requirements.txt
├── report/
│   ├── lab8.pdf
│   └── screenshots/
└── tests/
    └── test_menu.py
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

## Обробка дерева меню

`visible_menu` повертає нове дерево лише з доступними вузлами та прибирає зайві розділювачі. `available_actions` рекурсивно формує шляхи доступних дій, а `render_menu` створює відформатоване текстове меню. Усі три функції використовують структурний `match/case`; вузли є `frozen=True`, а контракт `RoleGated` описує доступ через структурну типізацію `Protocol`.
