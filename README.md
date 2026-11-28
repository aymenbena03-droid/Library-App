# 📚 Library Management System

A web-based Library Management System built with **Python, Flask, and MySQL**. This project provides a practical solution for managing books, library members, borrowing records, and library activity through a dashboard.

## ✨ Features

### 📖 Book Management
- Add new books with title, author, and publication year.
- Edit and delete book records.
- Search books by title or author.

### 👥 Member Management
- Register new library members.
- Edit member information.
- Delete member records.

### 🔄 Borrowing & Returning
- Record book borrowing transactions.
- Record book return dates.
- Prevent a book from being borrowed again while it is already on loan.
- Track active and overdue loans.

### 📊 Dashboard & Statistics
- View the total number of books and members.
- Monitor active and overdue loans.
- Display the most borrowed books.
- View recent borrowing activity.

### 🛡️ Database & Query Safety
- MySQL database integration.
- Parameterized SQL queries.
- Database credentials loaded through environment variables.
- Foreign key relationships between books, members, and loans.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Relational database |
| MySQL Connector/Python | Database connectivity |
| HTML | Page structure |
| CSS | User interface styling |

## 📂 Project Structure

```text
Library-App/
│
├── docs/
│   ├── Chapter4_SystemDesign.docx
│   ├── Chapter5_SystemTesting.docx
│   ├── Chapter5_SystemTesting.pdf
│   ├── DefenseSlides.pdf
│   ├── DefenseSlides.pptx
│   └── screenshots/
│
├── static/
│   └── style.css
│
├── templates/
│   ├── dashboard.html
│   ├── index.html
│   ├── loans.html
│   └── members.html
│
├── db.py
├── hello.py
├── requirements.txt
└── .gitignore
```

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/aymenbena03-droid/Library-App.git
cd Library-App
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Make sure MySQL Server is installed and running.

Create the database:

```sql
CREATE DATABASE library;
```

The application creates the required tables when its database initialization function runs.

### 5. Configure environment variables

Set your MySQL connection details in PowerShell:

```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_mysql_password"
$env:DB_NAME="library"
```

Replace the example password with your own MySQL password.

**Security note:** Never commit database passwords or `.env` files containing real credentials to GitHub.

### 6. Run the application

```bash
python hello.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🧪 Testing & Documentation

The `docs/` directory contains project documentation, system design and testing reports, presentation slides, and application testing screenshots.

## 🎯 Project Purpose

This project was developed as a practical software development project to apply Python programming, web development, relational database management, and SQL operations in a real-world library management scenario.

## 👨‍💻 Author

**Aymen Bentahar**

GitHub: [@aymenbena03-droid](https://github.com/aymenbena03-droid)

---

*Developed as an academic software development project.*