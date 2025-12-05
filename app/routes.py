from datetime import datetime
from functools import wraps
from typing import Optional

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    jsonify,
)
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user,
)

from app import db
from app.models import User, Equipment, Category, Location, Employee, Department

bp = Blueprint("main", __name__)


# ------------ допоміжне -----------

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return view_func(*args, **kwargs)

    return wrapper


# ------------ головна -------------

@bp.route("/")
def index():
    total_equipment = Equipment.query.count()
    total_categories = Category.query.count()
    total_departments = Department.query.count()
    return render_template(
        "index.html",
        total_equipment=total_equipment,
        total_categories=total_categories,
        total_departments=total_departments,
    )


# ------------ автентифікація ----------

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.equipment_list"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Вхід виконано успішно.", "success")
            next_page = request.args.get("next") or url_for("main.equipment_list")
            return redirect(next_page)
        flash("Невірний логін або пароль.", "danger")

    return render_template("login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Ви вийшли із системи.", "info")
    return redirect(url_for("main.login"))


@bp.route("/register", methods=["GET", "POST"])
def register():
    # Якщо користувач уже залогінений — не пускаємо на реєстрацію
    if current_user.is_authenticated:
        return redirect(url_for("main.equipment_list"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        full_name = request.form.get("full_name", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Перевірка обов'язкових полів
        if not username or not full_name or not password:
            flash("Усі поля є обовʼязковими.", "danger")
            return render_template("register.html")

        # Перевірка збігу паролів
        if password != confirm_password:
            flash("Паролі не співпадають.", "danger")
            return render_template("register.html")

        # Перевірка на існування логіну
        if User.query.filter_by(username=username).first():
            flash("Користувач з таким логіном вже існує.", "danger")
            return render_template("register.html")

        # Створюємо тільки звичайного користувача
        user = User(
            username=username,
            full_name=full_name,
            role="user"       # <-- фіксована роль
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash("Реєстрація успішна! Тепер увійдіть у систему.", "success")
        return redirect(url_for("main.login"))

    return render_template("register.html")



# ------------ обладнання --------------

@bp.route("/equipment")
@login_required
def equipment_list():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    category_id = request.args.get("category_id", "").strip()

    query = Equipment.query.join(Category, isouter=True).join(Location, isouter=True).join(
        Employee, isouter=True
    )

    if search:
        like_pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Equipment.name.ilike(like_pattern),
                Equipment.inventory_number.ilike(like_pattern),
                Equipment.serial_number.ilike(like_pattern),
            )
        )

    if status:
        query = query.filter(Equipment.status == status)

    if category_id:
        try:
            cid = int(category_id)
            query = query.filter(Equipment.category_id == cid)
        except ValueError:
            pass

    equipments = query.order_by(Equipment.id.desc()).all()
    categories = Category.query.order_by(Category.name).all()

    return render_template(
        "equipment_list.html",
        equipments=equipments,
        categories=categories,
        search=search,
        status=status,
        category_id=category_id,
    )


@bp.route("/equipment/add", methods=["GET", "POST"])
@login_required
def equipment_add():
    categories = Category.query.order_by(Category.name).all()
    locations = Location.query.order_by(Location.room_number).all()
    employees = Employee.query.order_by(Employee.full_name).all()

    if request.method == "POST":
        _save_equipment(None, categories, locations, employees)
        return redirect(url_for("main.equipment_list"))

    return render_template(
        "equipment_form.html",
        equipment=None,
        categories=categories,
        locations=locations,
        employees=employees,
    )


@bp.route("/equipment/<int:eq_id>/edit", methods=["GET", "POST"])
@login_required
def equipment_edit(eq_id: int):
    equipment = Equipment.query.get_or_404(eq_id)

    # лише адміністратор або автор запису
    if not current_user.is_admin and equipment.created_by_id != current_user.id:
        abort(403)

    categories = Category.query.order_by(Category.name).all()
    locations = Location.query.order_by(Location.room_number).all()
    employees = Employee.query.order_by(Employee.full_name).all()

    if request.method == "POST":
        _save_equipment(equipment, categories, locations, employees)
        return redirect(url_for("main.equipment_list"))

    return render_template(
        "equipment_form.html",
        equipment=equipment,
        categories=categories,
        locations=locations,
        employees=employees,
    )


@bp.route("/equipment/<int:eq_id>/delete", methods=["POST"])
@login_required
def equipment_delete(eq_id: int):
    equipment = Equipment.query.get_or_404(eq_id)

    # лише адміністратор або автор запису
    if not current_user.is_admin and equipment.created_by_id != current_user.id:
        abort(403)

    db.session.delete(equipment)
    db.session.commit()
    flash("Обладнання видалено.", "info")
    return redirect(url_for("main.equipment_list"))


def _save_equipment(
    equipment: Optional[Equipment],
    categories,
    locations,
    employees,
) -> None:
    """Спільна логіка створення/редагування."""
    name = request.form.get("name", "").strip()
    inventory_number = request.form.get("inventory_number", "").strip()
    serial_number = request.form.get("serial_number") or None
    purchase_date_raw = request.form.get("purchase_date") or None
    status = request.form.get("status") or "В експлуатації"
    category_id = request.form.get("category_id") or None
    location_id = request.form.get("location_id") or None
    employee_id = request.form.get("employee_id") or None

    purchase_date = None
    if purchase_date_raw:
        try:
            purchase_date = datetime.strptime(purchase_date_raw, "%Y-%m-%d").date()
        except ValueError:
            flash("Некоректний формат дати.", "warning")

    if not name or not inventory_number:
        flash("Назва та інвентарний номер є обовʼязковими.", "danger")
        return

    # Якщо створюємо новий запис
    if equipment is None:
        if Equipment.query.filter_by(inventory_number=inventory_number).first():
            flash("Обладнання з таким інвентарним номером вже існує.", "danger")
            return
        equipment = Equipment()
        equipment.created_by = current_user
        db.session.add(equipment)

    equipment.name = name
    equipment.inventory_number = inventory_number
    equipment.serial_number = serial_number
    equipment.purchase_date = purchase_date
    equipment.status = status

    equipment.category_id = int(category_id) if category_id else None
    equipment.location_id = int(location_id) if location_id else None
    equipment.employee_id = int(employee_id) if employee_id else None

    db.session.commit()
