from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ---------- Helper for DB Connection ----------
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='root',
        database='aarti',
        auth_plugin='mysql_native_password'
    )

# ---------- DB Setup ----------
def init_db():
    conn = get_db_connection()
    mycur = conn.cursor()
    mycur.execute('''CREATE TABLE IF NOT EXISTS contact (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        email VARCHAR(100) NOT NULL,
                        message TEXT NOT NULL
                    )''')
    mycur.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100),
                        email VARCHAR(100) UNIQUE,
                        password VARCHAR(255)
                    )''')
    mycur.execute('''CREATE TABLE IF NOT EXISTS admissions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100),
                        email VARCHAR(100),
                        phone VARCHAR(20),
                        date VARCHAR(50),
                        standard VARCHAR(50),
                        age INT
                    )''')
    conn.commit()
    conn.close()
    print("Database initialized.")

# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("web.html")

@app.route("/aboutus")
def about_us():
    return render_template("AboutUs.html")

@app.route("/teaching_body")
def teaching_body():
    return render_template("Teaching.html")

@app.route("/gallary")
def gallary():
    return render_template("Gallary.html")

@app.route("/director")
def director():
    return render_template("Director.html")

@app.route("/services")
def services():
    return render_template("Services.html")

@app.route("/branches")
def branches():
    return render_template("Branches.html")

# Combined GET and POST for Contact Us
@app.route("/contact_us", methods=["GET", "POST"])
def contact_us():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        try:
            conn = get_db_connection()
            mycur = conn.cursor()
            mycur.execute("INSERT INTO contact (name, email, message) VALUES (%s, %s, %s)", (name, email, message))
            conn.commit()
            flash("Message sent successfully!", "success")
        except Exception as e:
            flash(f"Error sending message: {str(e)}", "danger")
        finally:
            conn.close()
        return redirect("/")
    return render_template("contact_us.html")

@app.route("/login_register")
def login_register():
    return render_template("login_register.html")

# ---------- Register ----------
@app.route("/submit_register", methods=["POST"])
def submit_register():
    name = request.form["name"]
    email = request.form["email"]
    password = generate_password_hash(request.form["password"])
    try:
        conn = get_db_connection()
        mycur = conn.cursor()
        mycur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        conn.commit()
        flash("Registration successful!", "success")
    except mysql.connector.IntegrityError:
        flash("Email already exists.", "warning")
    finally:
        conn.close()
    return redirect("/login_register")

# ---------- Login ----------
@app.route("/submit_login", methods=["POST"])
def submit_login():
    email = request.form["loginEmail"]
    password = request.form["loginPassword"]
    conn = get_db_connection()
    mycur = conn.cursor()
    mycur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = mycur.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):
        session["user"] = user[1]  # user[1] = name
        flash("Login successful!", "success")
    else:
        flash("Invalid email or password.", "danger")
    return redirect("/")

# ---------- Reset Password ----------
@app.route("/reset_password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        email = request.form["email"]
        new_password = generate_password_hash(request.form["new_password"])
        try:
            conn = get_db_connection()
            mycur = conn.cursor()
            mycur.execute("UPDATE users SET password=%s WHERE email=%s", (new_password, email))
            conn.commit()
            if mycur.rowcount:
                flash("Password updated successfully.", "success")
            else:
                flash("Email not found.", "danger")
        except Exception as e:
            flash(f"Error updating password: {str(e)}", "danger")
        finally:
            conn.close()
        return redirect("/")
    return render_template("reset_password.html")

# ---------- Admission ----------
@app.route("/submit_online_admission", methods=["POST"])
def submit_online_admission():
    print(f"submitting admission data")
    data = (
        request.form["name"],
        request.form["email"],
        request.form["phone"],
        request.form["admission_date"],
        request.form["standard"],
        request.form["age"]
    )
    try:
        conn = get_db_connection()
        mycur = conn.cursor()
        mycur.execute('''INSERT INTO admissions (name, email, phone, date, standard, age)
                         VALUES (%s, %s, %s, %s, %s, %s)''', data)
        conn.commit()
        print(f"Admisssion data submitted")
        flash("Admission submitted!", "success")
    except Exception as e:
        flash(f"Error submitting admission: {str(e)}", "danger")
    finally:
        conn.close()
    return redirect("/")

# ---------- Admin Login ----------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials", "danger")
    return render_template("login.html")

# ---------- Admin Dashboard ----------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    
    conn = get_db_connection()
    mycur = conn.cursor()
    mycur.execute("SELECT name, email FROM users")
    users = mycur.fetchall()
    mycur.execute("SELECT * FROM admissions")
    admissions = mycur.fetchall()
    mycur.execute("SELECT * FROM contact")
    contacts = mycur.fetchall()
    conn.close()
    return render_template("admin.html", users=users, admissions=admissions, contacts=contacts)

# ---------- Admin Logout ----------
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
