from flask import Flask, request, render_template, render_template_string, redirect, make_response
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    c.execute("DELETE FROM users")
    c.execute("INSERT INTO users (username, password) VALUES ('admin','admin')")
    c.execute("INSERT INTO users (username, password) VALUES ('user','1234')")
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def index():
    return render_template("index.html")

# ================= SQLi =================
@app.route("/sqli", methods=["GET","POST"])
def sqli():
    result = ""
    if request.method == "POST":
        username = request.form.get("username")

        conn = sqlite3.connect('db.sqlite')
        c = conn.cursor()

        # ❌ SQLi
        query = f"SELECT * FROM users WHERE username = '{username}'"
        try:
            res = c.execute(query).fetchone()
            if res:
                result = f"Welcome {res[1]}"
            else:
                result = "User not found"
        except Exception as e:
            result = str(e)

        conn.close()

    return render_template("sqli.html", result=result)

# ================= XSS =================
@app.route("/xss")
def xss():
    name = request.args.get("name","")
    return render_template("xss.html", name=name)

# ================= COOKIE =================
@app.route("/cookie", methods=["GET","POST"])
def cookie():
    resp = make_response(render_template("cookie.html"))

    if request.method == "POST":
        username = request.form.get("username")
        resp.set_cookie("user", username)

    return resp

# ================= SSTI =================
@app.route("/ssti")
def ssti():
    name = request.args.get("name","Guest")
    template = f"Hello {name}"
    return render_template_string(template)

# ================= CSRF =================
@app.route("/transfer", methods=["GET","POST"])
def transfer():
    if request.method == "POST":
        amount = request.form.get("amount")
        return f"Transferred {amount} (no CSRF protection!)"
    return render_template("csrf.html")

# ================= IDOR =================
@app.route("/profile")
def profile():
    user_id = request.args.get("id", "1")

    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()

    # ❌ IDOR
    user = c.execute(f"SELECT * FROM users WHERE id = {user_id}").fetchone()

    conn.close()

    return render_template("idor.html", user=user)

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)