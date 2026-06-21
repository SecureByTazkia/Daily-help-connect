from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "dailyhelpconnect"

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        location TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        budget REAL,
        location TEXT,
        status TEXT,
        poster_id INTEGER,
        worker_id INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS reviews(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id INTEGER,
        rating INTEGER,
        comment TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        location = request.form["location"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        try:
            c.execute("""
            INSERT INTO users
            (name,phone,location,email,password,role)
            VALUES(?,?,?,?,?,?)
            """,
            (name,phone,location,email,password,role))

            conn.commit()

        except:
            return "Email already exists"

        conn.close()

        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        SELECT * FROM users
        WHERE email=? AND password=?
        """,(email,password))

        user = c.fetchone()

        conn.close()

        if user:
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            session["role"] = user[6]

            return redirect("/dashboard")

        return "Invalid Login"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session["user_name"],
        role=session["role"]
    )

@app.route("/post_task", methods=["GET","POST"])
def post_task():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "Poster":
        return "Only Posters can post tasks"

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        budget = request.form["budget"]
        location = request.form["location"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        INSERT INTO tasks
        (title,description,budget,location,status,poster_id)
        VALUES(?,?,?,?,?,?)
        """,
        (
            title,
            description,
            budget,
            location,
            "Pending",
            session["user_id"]
        ))

        conn.commit()
        conn.close()

        return redirect("/tasks")

    return render_template("post_task.html")

@app.route("/tasks")
def tasks():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM tasks")
    tasks = c.fetchall()

    conn.close()

    return render_template("tasks.html", tasks=tasks)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)