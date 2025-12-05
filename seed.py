from app import create_app, db
from app.models import Category, Department, Location, Employee

app = create_app()

with app.app_context():

    # --- Departments ---
    if Department.query.count() == 0:
        dept = Department(name="Інформаційні технології")
        db.session.add(dept)
        db.session.commit()
        print("[OK] Додано департамент «Інформаційні технології»")
    else:
        dept = Department.query.first()

    # --- Categories ---
    if Category.query.count() == 0:
        categories = [
            Category(name="Комп'ютери"),
            Category(name="Монітори"),
            Category(name="Мережеве обладнання"),
            Category(name="Периферія"),
            Category(name="Інше")
        ]
        db.session.add_all(categories)
        db.session.commit()
        print("[OK] Додано категорії")
    else:
        print("[INFO] Категорії вже існують")

    # --- Locations ---
    if Location.query.count() == 0:
        locations = [
            Location(room_number="101", department_id=dept.id),
            Location(room_number="203", department_id=dept.id),
            Location(room_number="305", department_id=dept.id)
        ]
        db.session.add_all(locations)
        db.session.commit()
        print("[OK] Додано аудиторії")
    else:
        print("[INFO] Аудиторії вже існують")

    # --- Employees ---
    if Employee.query.count() == 0:
        employees = [
            Employee(full_name="Іваненко Іван Іванович", position="Інженер", department_id=dept.id),
            Employee(full_name="Петренко Марія Миколаївна", position="Технік", department_id=dept.id),
            Employee(full_name="Коваленко Олег Васильович", position="Лаборант", department_id=dept.id),
            Employee(full_name="Крячко Нікіта Юрійович", position="Студент", department_id=dept.id)
        ]
        db.session.add_all(employees)
        db.session.commit()
        print("[OK] Додано відповідальних осіб")
    else:
        print("[INFO] Відповідальні вже існують")

    print("\n==== SEED DONE ====")
