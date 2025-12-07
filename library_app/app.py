import os

import psycopg2
from flask import Flask, redirect, render_template, request, url_for, session
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash


def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "library_db"),
        user=os.getenv("DB_USER", "gaussdb"),
        password=os.getenv("DB_PASSWORD", "YourPassword123!"),
    )


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


def init_db():
    params = dict(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        user=os.getenv("DB_USER", "gaussdb"),
        password=os.getenv("DB_PASSWORD", "YourPassword123!"),
    )

    try:
        conn = psycopg2.connect(dbname="postgres", **params)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", ("library_db",))
        exists = cur.fetchone() is not None
        if not exists:
            cur.execute("CREATE DATABASE library_db;")
        cur.close()
        conn.close()
    except Exception as e:
        print("init_db create database error:", e)

    try:
        conn2 = psycopg2.connect(dbname="library_db", **params)
        conn2.autocommit = True
        cur2 = conn2.cursor()
        cur2.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
              id SERIAL PRIMARY KEY,
              title VARCHAR(100) NOT NULL,
              author VARCHAR(100),
              publisher VARCHAR(100),
              publish_year INT,
              total_copies INT NOT NULL,
              available_copies INT NOT NULL
            );
            """
        )
        cur2.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
              id SERIAL PRIMARY KEY,
              username VARCHAR(50) UNIQUE NOT NULL,
              password_hash VARCHAR(255) NOT NULL
            );
            """
        )
        cur2.execute("SELECT COUNT(*) FROM admins;")
        admin_count = cur2.fetchone()[0]
        if admin_count == 0:
            default_username = os.getenv("ADMIN_USERNAME", "admin")
            default_password = os.getenv("ADMIN_PASSWORD", "admin123")
            password_hash = generate_password_hash(default_password)
            cur2.execute(
                "INSERT INTO admins (username, password_hash) VALUES (%s, %s);",
                (default_username, password_hash),
            )
        cur2.execute("SELECT COUNT(*) FROM books;")
        count = cur2.fetchone()[0]
        if count == 0:
            cur2.execute(
                """
                INSERT INTO books (title, author, publisher, publish_year, total_copies, available_copies)
                VALUES
                  ('数据库系统原理', '王珊', '高等教育出版社', 2019, 10, 10),
                  ('操作系统概念', 'Silberschatz', '机械工业出版社', 2018, 8, 8),
                  ('计算机网络', '谢希仁', '电子工业出版社', 2017, 12, 12),
                  ('数据结构与算法分析', 'Weiss', '机械工业出版社', 2016, 6, 6),
                  ('Python程序设计', 'Mark Lutz', '人民邮电出版社', 2020, 5, 5);
                """
            )
        cur2.close()
        conn2.close()
    except Exception as e:
        print("init_db create table error:", e)

@app.route("/")
def index():
    return redirect(url_for("books_list"))


@app.route("/books")
@login_required
def books_list():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title, author, available_copies FROM books ORDER BY id;"
    )
    books = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("books_list.html", books=books)


@app.route("/books/new")
@login_required
def new_book():
    return render_template("book_form.html", book=None)


@app.route("/books", methods=["POST"])
@login_required
def create_book():
    title = request.form["title"]
    author = request.form.get("author")
    publisher = request.form.get("publisher")
    publish_year = request.form.get("publish_year") or None
    total_copies = request.form.get("total_copies") or 0

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO books (title, author, publisher, publish_year, total_copies, available_copies) "
        "VALUES (%s, %s, %s, %s, %s, %s);",
        (title, author, publisher, publish_year, total_copies, total_copies),
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("books_list"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_id"):
        return redirect(url_for("books_list"))
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username, password_hash FROM admins WHERE username = %s;",
            (username,),
        )
        admin = cur.fetchone()
        cur.close()
        conn.close()
        if admin and check_password_hash(admin[2], password):
            session["admin_id"] = admin[0]
            session["admin_username"] = admin[1]
            return redirect(url_for("books_list"))
        error = "用户名或密码错误"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("admin_id", None)
    session.pop("admin_username", None)
    return redirect(url_for("login"))


@app.route("/books/<int:book_id>/edit")
@login_required
def edit_book(book_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title, author, publisher, publish_year, total_copies, available_copies "
        "FROM books WHERE id = %s;",
        (book_id,),
    )
    book = cur.fetchone()
    cur.close()
    conn.close()
    if book is None:
        return redirect(url_for("books_list"))
    return render_template("book_form.html", book=book)


@app.route("/books/<int:book_id>/update", methods=["POST"])
@login_required
def update_book(book_id):
    title = request.form["title"]
    author = request.form.get("author")
    publisher = request.form.get("publisher")
    publish_year = request.form.get("publish_year") or None
    total_copies = request.form.get("total_copies") or 0
    available_copies = request.form.get("available_copies") or 0

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE books SET title = %s, author = %s, publisher = %s, publish_year = %s, "
        "total_copies = %s, available_copies = %s WHERE id = %s;",
        (
            title,
            author,
            publisher,
            publish_year,
            total_copies,
            available_copies,
            book_id,
        ),
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("books_list"))


@app.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
def delete_book(book_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM books WHERE id = %s;", (book_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("books_list"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
