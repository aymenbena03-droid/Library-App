import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "aymen10",
    "database": "library"
}

# [FIX] Loan period as a constant instead of hardcoded 14
LOAN_PERIOD_DAYS = 14


def connect():
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(200) NOT NULL,
                    author VARCHAR(200) NOT NULL,
                    year VARCHAR(10)
                )
                """)
    cur.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(200) NOT NULL,
                    email VARCHAR(200) NOT NULL,
                    phone VARCHAR(50)
                )
                """)
    cur.execute("""
                CREATE TABLE IF NOT EXISTS loans (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    book_id INT NOT NULL,
                    member_id INT NOT NULL,
                    loan_date DATE NOT NULL,
                    return_date DATE,
                    FOREIGN KEY (book_id) REFERENCES books(id),
                    FOREIGN KEY (member_id) REFERENCES members(id)
                )
                """)
    conn.commit()
    cur.close()
    conn.close()


# ____BOOKS____

def add_book(title, author, year):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO books(title, author, year) VALUES(%s, %s, %s)",
        (title, author, year)
    )
    conn.commit()
    cur.close()
    conn.close()


def get_books():
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM books ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_book(book_id):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM books WHERE id=%s", (book_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def delete_book(book_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM books WHERE id=%s", (book_id,))
    conn.commit()
    cur.close()
    conn.close()


def update_book(book_id, title, author, year):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE books SET title=%s, author=%s, year=%s WHERE id=%s",
        (title, author, year, book_id)
    )
    conn.commit()
    cur.close()
    conn.close()


def search_books(query):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
                SELECT * FROM books
                WHERE title LIKE %s OR author LIKE %s
                ORDER BY id DESC""",
                (f"%{query}%", f"%{query}%"))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


# ____MEMBERS____

def add_member(name, email, phone):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO members(name, email, phone) values(%s,%s,%s)",
        (name, email, phone)
    )
    conn.commit()
    cur.close()
    conn.close()


def get_members():
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM members ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_member(member_id):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM members WHERE id=%s", (member_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def delete_member(member_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM members WHERE id=%s", (member_id,))
    conn.commit()
    cur.close()
    conn.close()


def update_member(member_id, name, email, phone):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE members SET name=%s, email=%s, phone=%s WHERE id=%s",
        (name, email, phone, member_id)
    )
    conn.commit()
    cur.close()
    conn.close()


# ____ LOANS ____

# [FIX] Return set of book IDs that are currently on loan
def get_active_book_ids():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT book_id FROM loans WHERE return_date IS NULL")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {row[0] for row in rows}


# [FIX] Guard against double-borrowing: returns False if book already on loan
def add_loan(book_id, member_id, loan_date):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM loans WHERE book_id=%s AND return_date IS NULL",
        (book_id,)
    )
    if cur.fetchone():
        cur.close()
        conn.close()
        return False

    cur.execute(
        "INSERT INTO loans(book_id, member_id, loan_date) VALUES(%s,%s,%s)",
        (book_id, member_id, loan_date)
    )
    conn.commit()
    cur.close()
    conn.close()
    return True


def get_loans():
    conn = connect()
    cur = conn.cursor(dictionary=True)

    # [CHANGE 1] Added CASE WHEN ... to compute is_overdue per row.
    #   - Returns 1 if the loan is still out AND older than LOAN_PERIOD_DAYS
    #   - Returns 0 otherwise
    #   - LOAN_PERIOD_DAYS is passed as a parameter (%s), not hardcoded
    cur.execute("""
                SELECT l.id, b.title, m.name AS member_name,
                       l.loan_date, l.return_date,
                       CASE
                           WHEN l.return_date IS NULL
                                AND DATEDIFF(CURDATE(), l.loan_date) > %s
                           THEN 1 ELSE 0
                       END AS is_overdue
                FROM loans l
                JOIN books b ON b.id = l.book_id
                JOIN members m ON m.id = l.member_id
                ORDER BY l.id DESC
                """,
                (LOAN_PERIOD_DAYS,))  # [CHANGE 2] pass LOAN_PERIOD_DAYS as parameter

    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_loan(loan_id):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
                SELECT l.id, b.title, m.name AS member_name,
                       l.loan_date, l.return_date
                FROM loans l
                JOIN books b ON b.id = l.book_id
                JOIN members m ON m.id = l.member_id
                WHERE l.id= %s""",
                (loan_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def return_loan(loan_id, return_date):
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE loans SET return_date= %s WHERE id= %s",
        (return_date, loan_id)
    )
    conn.commit()
    cur.close()
    conn.close()


def delete_loan(loan_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM loans WHERE id= %s", (loan_id,))
    conn.commit()
    cur.close()
    conn.close()


# ___ Dashboard ___

def count_books():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM books")
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0]


def count_members():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM members")
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0]


def count_active_loans():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM loans WHERE return_date IS NULL")
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0]


# [FIX] Use LOAN_PERIOD_DAYS constant
def count_overdue_loans():
    conn = connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*) FROM loans "
        "WHERE return_date IS NULL AND DATEDIFF(CURDATE(), loan_date) > %s",
        (LOAN_PERIOD_DAYS,)
    )
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0]


# [FIX] GROUP BY includes title to satisfy ONLY_FULL_GROUP_BY in MySQL 8
def most_borrowed_books(limit=5):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
                SELECT b.title, COUNT(*) AS times
                FROM loans l
                JOIN books b ON b.id = l.book_id
                GROUP BY b.id, b.title
                ORDER BY times DESC
                LIMIT %s""",
                (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def recent_loans(limit=5):
    conn = connect()
    cur = conn.cursor(dictionary=True)

    # [CHANGE 1] Added CASE WHEN ... to compute is_overdue per row,
    #   same as get_loans(). Uses LOAN_PERIOD_DAYS as a parameter.
    cur.execute("""
                SELECT l.id, b.title, m.name AS member_name,
                       l.loan_date, l.return_date,
                       CASE
                           WHEN l.return_date IS NULL
                                AND DATEDIFF(CURDATE(), l.loan_date) > %s
                           THEN 1 ELSE 0
                       END AS is_overdue
                FROM loans l
                JOIN books b ON b.id = l.book_id
                JOIN members m ON m.id = l.member_id
                ORDER BY l.id DESC
                LIMIT %s""",
                (LOAN_PERIOD_DAYS, limit))  # [CHANGE 2] two params now
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows