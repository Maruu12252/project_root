from flask import current_app
from app.models import db


def raw_insert_equipment(name: str, inventory_number: str):
    sql = """
        INSERT INTO equipment (name, inventory_number, status)
        VALUES (:name, :inventory_number, :status)
    """
    params = {"name": name, "inventory_number": inventory_number, "status": "В експлуатації"}
    db.session.execute(db.text(sql), params)
    db.session.commit()


def raw_select_all_equipment():
    sql = "SELECT id, name, inventory_number, status FROM equipment"
    result = db.session.execute(db.text(sql))
    return result.fetchall()


def raw_update_equipment_status(equipment_id: int, new_status: str):
    sql = """
        UPDATE equipment
        SET status = :status
        WHERE id = :id
    """
    db.session.execute(db.text(sql), {"status": new_status, "id": equipment_id})
    db.session.commit()


def raw_delete_equipment(equipment_id: int):
    sql = "DELETE FROM equipment WHERE id = :id"
    db.session.execute(db.text(sql), {"id": equipment_id})
    db.session.commit()
