from flask import Flask, render_template, request, redirect, session
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key="secret"

db=mysql.connector.connect(
host="localhost",
user="root",
password="",
database="student_attendance"
)

cursor=db.cursor(buffered=True)

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/login",methods=["POST"])
def login_user():

    username=request.form["username"]
    password=request.form["password"]

    cursor.execute(
    "SELECT * FROM users WHERE username=%s AND password=%s",
    (username,password)
    )

    user=cursor.fetchone()

    if user:
        session["user"]=user[1]
        return redirect("/dashboard")

    return "Invalid Login"

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    return render_template("dashboard.html")

@app.route("/add_student",methods=["GET","POST"])
def add_student():

    if request.method=="POST":

        name=request.form["name"]
        email=request.form["email"]
        department=request.form["department"]

        cursor.execute(
        "INSERT INTO students(name,email,department) VALUES(%s,%s,%s)",
        (name,email,department)
        )

        db.commit()

        return redirect("/students")

    return render_template("add_student.html")

@app.route("/students")
def students():

    cursor.execute("SELECT * FROM students")

    data=cursor.fetchall()

    return render_template("students.html",students=data)

@app.route("/mark_attendance",methods=["GET","POST"])
def mark_attendance():

    cursor.execute("SELECT * FROM students")
    students=cursor.fetchall()

    if request.method=="POST":

        student_id=request.form["student_id"]
        status=request.form["status"]

        today=date.today()

        cursor.execute(
        "INSERT INTO attendance(student_id,date,status) VALUES(%s,%s,%s)",
        (student_id,today,status)
        )

        db.commit()

        return redirect("/attendance_records")

    return render_template("mark_attendance.html",students=students)

@app.route("/attendance_records")
def attendance_records():

    cursor.execute("""
    SELECT students.name,attendance.date,attendance.status
    FROM attendance
    JOIN students ON attendance.student_id=students.id
    """)

    data=cursor.fetchall()

    return render_template("attendance_records.html",records=data)

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

if __name__=="__main__":
    app.run(debug=True)