from datetime import date
from typing import Optional

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db, login_manager


@login_manager.user_loader
def load_user(user_id: str) -> Optional["User"]:
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")

    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    equipments = db.relationship("Equipment", back_populates="category")

    def __repr__(self):
        return f"<Category {self.name}>"


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), unique=True, nullable=False)

    locations = db.relationship("Location", back_populates="department")
    employees = db.relationship("Employee", back_populates="department")

    def __repr__(self):
        return f"<Department {self.name}>"


class Location(db.Model):
    __tablename__ = "locations"

    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(50), nullable=False)

    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )
    department = db.relationship("Department", back_populates="locations")

    equipments = db.relationship("Equipment", back_populates="location")

    def __repr__(self):
        return f"<Location {self.room_number} ({self.department.name})>"


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    position = db.Column(db.String(100), nullable=True)

    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )
    department = db.relationship("Department", back_populates="employees")

    equipments = db.relationship("Equipment", back_populates="employee")

    def __repr__(self):
        return f"<Employee {self.full_name} ({self.department.name})>"


class Equipment(db.Model):
    __tablename__ = "equipment"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)

    inventory_number = db.Column(db.String(50), unique=True, nullable=False)
    serial_number = db.Column(db.String(100), nullable=True)
    purchase_date = db.Column(db.Date, nullable=True)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="В експлуатації"
    )

    # хто створив цей запис (для прав доступу)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_by = db.relationship("User", backref="created_equipment", lazy="joined")

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"))
    category = db.relationship("Category", back_populates="equipments")

    location_id = db.Column(db.Integer, db.ForeignKey("locations.id"))
    location = db.relationship("Location", back_populates="equipments")

    employee_id = db.Column(db.Integer, db.ForeignKey("employees.id"))
    employee = db.relationship("Employee", back_populates="equipments")

    def __repr__(self):
        return f"<Equipment {self.name} ({self.inventory_number})>"


class InventoryAct(db.Model):
    __tablename__ = "inventory_acts"

    id = db.Column(db.Integer, primary_key=True)
    act_number = db.Column(db.String(50), unique=True, nullable=False)
    act_date = db.Column(db.Date, nullable=False, default=date.today)

    def __repr__(self):
        return f"<InventoryAct {self.act_number}>"


class InventoryRecord(db.Model):
    __tablename__ = "inventory_records"

    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(
        db.Integer, db.ForeignKey("equipment.id"), nullable=False
    )
    act_id = db.Column(
        db.Integer, db.ForeignKey("inventory_acts.id"), nullable=False
    )

    condition = db.Column(db.String(50), nullable=False, default="В нормі")
    comments = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<InventoryRecord {self.id}>"
