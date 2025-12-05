PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    password_hash VARCHAR(255) NOT NULL
);

INSERT INTO users (id, username, full_name, role, password_hash) VALUES
(1, 'admin', 'Адміністратор Системи', 'admin', 'admin');


CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL UNIQUE
);

INSERT INTO departments (id, name) VALUES
(1, 'Інформаційні технології');


CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE
);

INSERT INTO categories (id, name) VALUES
(1, 'Комп''ютери'),
(2, 'Монітори'),
(3, 'Мережеве обладнання'),
(4, 'Периферія'),
(5, 'Інше');


CREATE TABLE locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number VARCHAR(50) NOT NULL,
    department_id INTEGER NOT NULL,
    FOREIGN KEY(department_id) REFERENCES departments(id)
);

INSERT INTO locations (id, room_number, department_id) VALUES
(1, '101', 1),
(2, '203', 1),
(3, '305', 1);


CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR(150) NOT NULL,
    position VARCHAR(100),
    department_id INTEGER NOT NULL,
    FOREIGN KEY(department_id) REFERENCES departments(id)
);

INSERT INTO employees (id, full_name, position, department_id) VALUES
(1, 'Іваненко Петро Миколайович', 'Лаборант', 1),
(2, 'Сидоренко Анна Юріївна', 'Інженер', 1);


CREATE TABLE equipment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    inventory_number VARCHAR(50) NOT NULL UNIQUE,
    serial_number VARCHAR(100),
    purchase_date DATE,
    status VARCHAR(30) NOT NULL DEFAULT 'В експлуатації',

    created_by_id INTEGER,
    category_id INTEGER,
    location_id INTEGER,
    employee_id INTEGER,

    FOREIGN KEY(created_by_id) REFERENCES users(id),
    FOREIGN KEY(category_id) REFERENCES categories(id),
    FOREIGN KEY(location_id) REFERENCES locations(id),
    FOREIGN KEY(employee_id) REFERENCES employees(id)
);

INSERT INTO equipment 
(id, name, inventory_number, serial_number, purchase_date, status, created_by_id, category_id, location_id, employee_id)
VALUES
(1, 'Системний блок Dell OptiPlex', 'INV-001', 'SN-10001', '2020-02-10', 'В експлуатації', 1, 1, 1, 1),
(2, 'Монітор Samsung 24"', 'INV-002', 'SN-20002', '2019-05-12', 'В експлуатації', 1, 2, 1, 1),
(3, 'Комутатор TP-Link TL-SG108', 'INV-003', 'SN-30003', '2021-03-15', 'В експлуатації', 1, 3, 2, 2);


CREATE TABLE inventory_acts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    act_number VARCHAR(50) NOT NULL UNIQUE,
    act_date DATE NOT NULL
);

INSERT INTO inventory_acts (id, act_number, act_date) VALUES
(1, 'ACT-2024-001', '2024-01-15');


CREATE TABLE inventory_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_id INTEGER NOT NULL,
    act_id INTEGER NOT NULL,
    condition VARCHAR(50) NOT NULL DEFAULT 'В нормі',
    comments TEXT,

    FOREIGN KEY(equipment_id) REFERENCES equipment(id),
    FOREIGN KEY(act_id) REFERENCES inventory_acts(id)
);

INSERT INTO inventory_records (id, equipment_id, act_id, condition, comments) VALUES
(1, 1, 1, 'В нормі', NULL),
(2, 2, 1, 'В нормі', NULL),
(3, 3, 1, 'Потребує діагностики', 'Виявлено перебої у роботі порту');


COMMIT;
PRAGMA foreign_keys=ON;
