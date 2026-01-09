from flask import Flask, render_template, request, redirect, url_for, session
import joblib

app = Flask(__name__)
app.secret_key = "soil_secret_key"

# LOAD MODEL PIPELINE (MODEL + SCALER)
model = joblib.load("knn_pipeline.pkl")

# Simple in-memory users (for demo)
users = {}

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        users[username] = password
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in users and users[username] == password:
            session["user"] = username
            return redirect(url_for("predict"))
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user" not in session:
        return redirect(url_for("login"))

    prediction = None

    if request.method == "POST":
        try:
            features = [[
                float(request.form["avg_pm1"]),
                float(request.form["avg_pm2"]),
                float(request.form["avg_pm3"]),
                float(request.form["avg_am"]),
                float(request.form["avg_lum"]),
                float(request.form["avg_temp"]),
                float(request.form["avg_humd"]),
                float(request.form["avg_pres"])
            ]]

            prediction = round(model.predict(features)[0], 2)

        except Exception as e:
            return f"Error in input: {e}"

    return render_template("predict.html", prediction=prediction)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
