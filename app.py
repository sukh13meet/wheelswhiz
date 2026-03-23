from flask import Flask,render_template,request,redirect,session, flash
from db import get_db

app = Flask(__name__)
app.secret_key="wheelswhiz"


@app.route("/")
def home():
    return render_template("index.html")





@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor(dictionary=True)

        # Check existing email
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user:
            flash("Email already exists!", "danger")
            return redirect("/register")

        # Insert new user
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO users(username,email,password) VALUES(%s,%s,%s)",
            (username, email, password)
        )

        db.commit()

        flash("Registration successful! Please login.", "success")
        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/vehicles")

        else:
            flash("Invalid email or password!", "danger")
            return redirect("/login")

    return render_template("login.html")
    
@app.route("/vehicles")
def vehicles():

    db=get_db()
    cursor=db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM vehicles")

    data=cursor.fetchall()

    return render_template("vehicles.html",vehicles=data)


@app.route("/book/<id>")
def book(id):

    user=session["user_id"]

    db=get_db()
    cursor=db.cursor()

    sql="INSERT INTO bookings(user_id,vehicle_id) VALUES(%s,%s)"
    cursor.execute(sql,(user,id))

    db.commit()

    return redirect("/bookings")



@app.route("/bookings")
def bookings():

    if "user_id" not in session:
        return redirect("/login")

    user = session["user_id"]

    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
    SELECT vehicles.name,vehicles.type,bookings.booking_date
    FROM bookings
    JOIN vehicles ON vehicles.id=bookings.vehicle_id
    WHERE bookings.user_id=%s
    """

    cursor.execute(query,(user,))
    data = cursor.fetchall()

    return render_template("bookings.html", bookings=data)


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

app.run(debug=True)
