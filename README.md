# Система інвентаризації обладнання

Веб-застосунок для обліку обладнання в університеті.  
Проєкт реалізує базу даних для зберігання інформації про обладнання, категорії, локації та відповідальних осіб, а також CRUD-операції через веб-інтерфейс.  
Розроблено в рамках курсової роботи з дисципліни «Бази даних та інформаційні системи».

## 1. Короткий опис проєкту

Система дозволяє:
- зберігати дані про обладнання (назва, інвентарний номер, статус тощо);
- виконувати операції створення, перегляду, оновлення та видалення записів;
- керувати довідниками (категорії, локації, співробітники);
- забезпечувати авторизацію користувачів;
- працювати з SQLite через ORM SQLAlchemy та raw SQL.

У проєкті реалізовано архітектуру MVC (Flask + шаблони Jinja2), а структура бази даних відповідає логічній моделі, спроєктованій у ході роботи.

## 2. Вимоги

### Мови та технології
- Python **3.9+**
- Flask **2.x**
- SQLAlchemy **1.4+**
- Jinja2

### Система керування базами даних
- **SQLite 3** (вбудована, окремо встановлювати не потрібно)

### Інші залежності
Встановлюються через:

pip install -r requirements.txt


## 3. Інструкція з встановлення та запуску

### Крок 1. Клонування репозиторію

git clone <посилання-на-репозиторій>
cd project_root


### Крок 2. Створення віртуального середовища
python3 -m venv venv
source venv/bin/activate # macOS/Linux
venv\Scripts\activate # Windows


### Крок 3. Встановлення залежностей

pip install -r requirements.txt


### Крок 4. Конфігурація

У системі використовується файл `config.py`:

```python
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change_me_secret_key")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'inventory.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```
Для створення власної конфігурації:
Створіть файл .env
Додайте:
```
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///inventory.db
```
Завантажте змінні:
```
export SECRET_KEY="your_secret_key"
export DATABASE_URL="sqlite:///inventory.db"
```
Рекомендується додати в репозиторій файл config.example:
```
SECRET_KEY=change_me
DATABASE_URL=sqlite:///inventory.db
```

### Крок 5. Запуск застосунку
```
python run.py
```
Система буде доступна за адресою:
```
http://localhost:5000
```
## 4. Приклади запитів (відтворення основних сценаріїв)
### 4.1 CRUD через ORM SQLAlchemy
Додавання
```
eq = Equipment(
    name="Принтер HP LaserJet",
    inventory_number="INV-00123",
    status="В експлуатації"
)
db.session.add(eq)
db.session.commit()
```
Читання
```
items = Equipment.query.all()
```
Оновлення
```
item = Equipment.query.get(1)
item.status = "На складі"
db.session.commit()
```
Видалення
```
item = Equipment.query.get(1)
db.session.delete(item)
db.session.commit()
```
### 4.2. CRUD через «чистий» SQL

INSERT
```
INSERT INTO equipment (name, inventory_number, status)
VALUES ('Сканер Canon', 'INV-00999', 'В експлуатації');
```
SELECT
```
SELECT id, name, inventory_number, status
FROM equipment;
```
UPDATE
```
UPDATE equipment
SET status = 'Списано'
WHERE id = 1;
```
DELETE
```
DELETE FROM equipment
WHERE id = 1;
```
## 5. Структура проєкту (cкорочена)  
```
project_root/
│ run.py
│ config.py
│ requirements.txt
│ README.md
│ inventory.db
│
├── app/    
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── templates/
│   └── static/
│
└── sql/
    └── dump.sql
```
