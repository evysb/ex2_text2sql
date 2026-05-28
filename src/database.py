import sqlite3
from pathlib import Path
from typing import Tuple, List

def init_database(db_path: Path) -> None:
    """
    Initializes the SQLite database. Creates tables and populates them
    idempotently with mock e-commerce data.
    """
    # Ensure parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    # Enable foreign keys support in SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    # 1. Create Tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        city TEXT NOT NULL,
        signup_date TEXT NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    """)

    # 2. Seed Data
    # Seeding Customers
    customers_data = [
        (1, "João Silva", "joao.silva@email.com", "São Paulo", "2026-01-15"),
        (2, "Maria Oliveira", "maria.oliveira@email.com", "Rio de Janeiro", "2026-02-20"),
        (3, "Pedro Souza", "pedro.souza@email.com", "Belo Horizonte", "2026-03-10"),
        (4, "Ana Costa", "ana.costa@email.com", "São Paulo", "2026-03-15"),
        (5, "Lucas Pereira", "lucas.pereira@email.com", "Porto Alegre", "2026-04-01"),
        (6, "Juliana Lima", "juliana.lima@email.com", "Salvador", "2026-04-10"),
        (7, "Carlos Rodrigues", "carlos.rodrigues@email.com", "Rio de Janeiro", "2026-04-20"),
        (8, "Beatriz Santos", "beatriz.santos@email.com", "Curitiba", "2026-05-01"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO customers (customer_id, name, email, city, signup_date) VALUES (?, ?, ?, ?, ?)",
        customers_data
    )

    # Seeding Products
    products_data = [
        (1, "Smartphone Galaxy S24", "Eletrônicos", 5999.00, 15),
        (2, "Notebook Dell Inspiron", "Informática", 4500.00, 8),
        (3, "Monitor Gamer 27\"", "Informática", 1299.90, 12),
        (4, "Teclado Mecânico RGB", "Acessórios", 349.90, 25),
        (5, "Fone de Ouvido Bluetooth", "Eletrônicos", 299.00, 40),
        (6, "Cadeira Gamer Pro", "Móveis", 1599.00, 5),
        (7, "Mouse Sem Fio", "Acessórios", 89.90, 50),
        (8, "Carregador Rápido USB-C", "Acessórios", 79.90, 100),
        (9, "Smart TV 55\" 4K", "Eletrônicos", 2799.00, 10),
        (10, "Suporte Articulado Monitor", "Móveis", 199.00, 18),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO products (product_id, name, category, price, stock) VALUES (?, ?, ?, ?, ?)",
        products_data
    )

    # Seeding Orders
    orders_data = [
        (1, 1, "2026-05-02", "delivered"),
        (2, 2, "2026-05-05", "paid"),
        (3, 3, "2026-05-10", "shipped"),
        (4, 1, "2026-05-12", "pending"),
        (5, 4, "2026-05-14", "cancelled"),
        (6, 5, "2026-05-15", "delivered"),
        (7, 6, "2026-05-18", "delivered"),
        (8, 2, "2026-05-20", "cancelled"),
        (9, 7, "2026-05-21", "paid"),
        (10, 8, "2026-05-22", "pending"),
        (11, 3, "2026-05-24", "shipped"),
        (12, 4, "2026-05-25", "delivered"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO orders (order_id, customer_id, order_date, status) VALUES (?, ?, ?, ?)",
        orders_data
    )

    # Seeding Order Items
    order_items_data = [
        (1, 1, 1, 1, 5999.00),
        (2, 1, 8, 2, 79.90),
        (3, 2, 2, 1, 4500.00),
        (4, 3, 5, 2, 299.00),
        (5, 3, 4, 1, 349.90),
        (6, 4, 7, 1, 89.90),
        (7, 5, 3, 1, 1299.90),
        (8, 6, 6, 1, 1599.00),
        (9, 6, 8, 1, 79.90),
        (10, 7, 9, 1, 2799.00),
        (11, 7, 7, 2, 89.90),
        (12, 8, 1, 1, 5999.00),
        (13, 9, 10, 2, 199.00),
        (14, 10, 5, 1, 299.00),
        (15, 11, 2, 1, 4500.00),
        (16, 11, 4, 1, 349.90),
        (17, 12, 3, 1, 1299.90),
        (18, 12, 8, 3, 79.90),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO order_items (item_id, order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?, ?)",
        order_items_data
    )

    conn.commit()
    conn.close()

def get_schema_description(db_path: Path) -> str:
    """
    Extracts table definitions (DDLs) from sqlite_master.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cursor.fetchall()
    conn.close()

    schema_list = []
    for table in tables:
        if table[0]:
            schema_list.append(table[0])
    
    return "\n\n".join(schema_list)

def execute_query(db_path: Path, sql: str) -> Tuple[List[str], List[Tuple]]:
    """
    Executes a SQL query on the database.
    Returns a tuple with the column names and list of rows.
    Exceptions are not handled here to let the caller manage them.
    """
    conn = sqlite3.connect(db_path)
    # Enable foreign keys for queries too (just in case)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()
    
    cursor.execute(sql)
    
    # Get column names
    columns = [description[0] for description in cursor.description] if cursor.description else []
    rows = cursor.fetchall()
    
    conn.close()
    return columns, rows
