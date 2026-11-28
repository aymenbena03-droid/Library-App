from flask import Flask, render_template, request, redirect
from datetime import date
import mysql.connector
import db


app = Flask(__name__)

db.init_db()


@app.route("/", methods=["GET", "POST"])
def home():
    message = None
    message_type = None

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        year = request.form["year"].strip()

        if title and author and year:
            db.add_book(title, author, year)
            message = f"Added '{title}' by {author} {year} successfully!"
            message_type = "ok"
        else:
            message = "Please Add a Book!"
            message_type = "warning"

    query = request.args.get("q", "").strip()

    if "q" in request.args and not query:
        message = "Please Enter a Search Term"
        message_type = "warning"

    if query:
        books = db.search_books(query)
    else:
        books = db.get_books()

    total = len(db.get_books())

    return render_template("index.html",
                           books=books,
                           total=total,
                           query=query,
                           message=message,
                           message_type=message_type)


# [FIX] Catch FK error: can't delete a book that has loan history
@app.route("/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    try:
        db.delete_book(book_id)
    except mysql.connector.errors.IntegrityError:
        books = db.get_books()
        return render_template("index.html",
                               books=books,
                               total=len(books),
                               query="",
                               message="Cannot delete this book — it has loan records.",
                               message_type="warning")
    return redirect("/")


@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    message = None
    message_type = None

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        year = request.form["year"].strip()

        if title and author and year:
            db.update_book(book_id, title, author, year)
            return redirect("/")
        else:
            message = "All fields are required!"
            message_type = "warning"

    book = db.get_book(book_id)
    books = db.get_books()

    return render_template("index.html",
                           book=book,
                           books=books,
                           total=len(books),
                           query="",
                           message=message,
                           message_type=message_type)


@app.route("/members", methods=["GET", "POST"])
def members():
    message = None
    message_type = None

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()

        if name and email:
            db.add_member(name, email, phone)
            message = f"Added '{name}' successfully!"
            message_type = "ok"
        else:
            message = "Name and Email are required!"
            message_type = "warning"

    members_list = db.get_members()

    return render_template("members.html",
                           member=None,
                           members=members_list,
                           message=message,
                           message_type=message_type)


# [FIX] Catch FK error: can't delete a member who has loan history
@app.route("/members/delete/<int:member_id>", methods=["POST"])
def delete_member(member_id):
    try:
        db.delete_member(member_id)
    except mysql.connector.errors.IntegrityError:
        members_list = db.get_members()
        return render_template("members.html",
                               member=None,
                               members=members_list,
                               message="Cannot delete this member — they have loan records.",
                               message_type="warning")
    return redirect("/members")


@app.route("/members/edit/<int:member_id>", methods=["GET", "POST"])
def edit_member(member_id):
    message = None
    message_type = None

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()

        if name and email:
            db.update_member(member_id, name, email, phone)
            return redirect("/members")
        else:
            message = "Name and Email are required!"
            message_type = "warning"

    member = db.get_member(member_id)
    members_list = db.get_members()

    return render_template("members.html",
                           member=member,
                           members=members_list,
                           message=message,
                           message_type=message_type)


@app.route("/loans", methods=["GET", "POST"])
def loans():
    message = None
    message_type = None

    if request.method == "POST":
        book_id = request.form["book_id"]
        member_id = request.form["member_id"]
        loan_date = date.today().isoformat()

        if book_id and member_id:
            # [FIX] add_loan now returns True/False
            success = db.add_loan(int(book_id), int(member_id), loan_date)
            if success:
                message = "Book loaned successfully!"
                message_type = "ok"
            else:
                message = "This book is already on loan."
                message_type = "warning"
        else:
            message = "Select a book and a member!"
            message_type = "warning"

    loans_list = db.get_loans()
    books_list = db.get_books()
    members_list = db.get_members()

    # [FIX] Pass set of book IDs currently on loan so template can hide them
    active_book_ids = db.get_active_book_ids()

    return render_template("loans.html",
                           loans=loans_list,
                           books=books_list,
                           members=members_list,
                           active_book_ids=active_book_ids,
                           message=message,
                           message_type=message_type)


@app.route("/loans/return/<int:loan_id>", methods=["POST"])
def return_loan_route(loan_id):
    db.return_loan(loan_id, date.today().isoformat())
    return redirect("/loans")


@app.route("/loans/delete/<int:loan_id>", methods=["POST"])
def delete_loan(loan_id):
    db.delete_loan(loan_id)
    return redirect("/loans")


@app.route("/dashboard")
def dashboard():
    stats = {
        "books": db.count_books(),
        "members": db.count_members(),
        "active_loans": db.count_active_loans(),
        "overdue_loans": db.count_overdue_loans()
    }
    top_books = db.most_borrowed_books(5)
    recent = db.recent_loans(5)

    return render_template("dashboard.html",
                           stats=stats,
                           top_books=top_books,
                           recent=recent)


if __name__ == "__main__":
    app.run(debug=True)