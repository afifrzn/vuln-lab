from flask import Flask, request, render_template, render_template_string, make_response
import pymysql
from config import *

app = Flask(__name__)

# ================= DB CONNECTION =================
def get_db():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

# ================= INIT DATABASE + DUMMY DATA =================
def init_db():
    conn = get_db()
    with conn.cursor() as c:

        # USERS
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50),
            password VARCHAR(50),
            role VARCHAR(20)
        )
        """)

        # NOTES (IDOR)
        c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            content TEXT
        )
        """)

        # TRANSACTIONS (CSRF)
        c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            amount INT,
            description VARCHAR(100)
        )
        """)

        # RESET DATA
        c.execute("DELETE FROM users")
        c.execute("DELETE FROM notes")
        c.execute("DELETE FROM transactions")

        # USERS
        c.execute("""
        INSERT INTO users (username,password,role) VALUES
        ('admin','admin','admin'),
        ('budi','1234','user'),
        ('siti','password','user'),
        ('andi','qwerty','user')
        """)

        # NOTES (PRIVATE DATA)
        c.execute("""
        INSERT INTO notes (user_id,content) VALUES
        (1,'Admin secret: password server = root123'),
        (2,'Budi pin ATM = 123456'),
        (3,'Siti email password = siti123'),
        (4,'Andi backup code = 999999')
        """)

        # TRANSACTIONS
        c.execute("""
        INSERT INTO transactions (user_id,amount,description) VALUES
        (1,1000000,'Admin transfer'),
        (2,50000,'Beli pulsa'),
        (3,75000,'Bayar listrik'),
        (4,20000,'Topup game')
        """)

    conn.commit()
    conn.close()

# ================= ROUTES =================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/init")
def init():
    init_db()
    return "DB Initialized with dummy data!"

# ================= SQLi =================
@app.route("/sqli", methods=["GET","POST"])
def sqli():
    result = ""
    if request.method == "POST":
        username = request.form.get("username")

        conn = get_db()
        with conn.cursor() as c:
            # ❌ SQL Injection
            query = f"SELECT * FROM users WHERE username = '{username}'"
            try:
                c.execute(query)
                res = c.fetchone()
                if res:
                    result = f"Welcome {res['username']}"
                else:
                    result = "User not found"
            except Exception as e:
                result = str(e)
        conn.close()

    return render_template("sqli.html", result=result)

# ================= XSS (REFLECTED) =================
@app.route("/xss")
def xss():
    name = request.args.get("name","")
    # ❌ VULNERABLE
    return render_template("xss.html", name=name)

# ================= COOKIE =================
@app.route("/cookie", methods=["GET","POST"])
def cookie():
    resp = make_response(render_template("cookie.html"))

    if request.method == "POST":
        username = request.form.get("username")

        # ❌ INSECURE COOKIE
        resp.set_cookie("user", username)

    return resp

# ================= SSTI =================
@app.route("/ssti")
def ssti():
    name = request.args.get("name","Guest")

    # ❌ SSTI
    template = f"Hello {name}"
    return render_template_string(template)

# ================= CSRF =================
@app.route("/transfer", methods=["GET","POST"])
def transfer():
    message = ""

    if request.method == "POST":
        user_id = request.form.get("user_id")
        amount = request.form.get("amount")

        conn = get_db()
        with conn.cursor() as c:
            # ❌ NO CSRF PROTECTION
            c.execute(f"INSERT INTO transactions (user_id,amount,description) VALUES ({user_id},{amount},'Transfer')")
        conn.commit()
        conn.close()

        message = f"Transferred {amount} from user {user_id}"

    return render_template("csrf.html", message=message)

# ================= IDOR =================
@app.route("/profile")
def profile():
    user_id = request.args.get("id","1")

    conn = get_db()
    with conn.cursor() as c:
        # ❌ IDOR
        c.execute(f"SELECT * FROM users WHERE id = {user_id}")
        user = c.fetchone()

        c.execute(f"SELECT * FROM notes WHERE user_id = {user_id}")
        notes = c.fetchall()

    conn.close()

    return render_template("idor.html", user=user, notes=notes)

# ================= RUN =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)