from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Create instance folder if missing
os.makedirs("instance", exist_ok=True)

db = SQLAlchemy(app)
#hello
# ------------------------
# DATABASE MODEL
# -------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    college = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    password = db.Column(db.String(200))
    nfc_tag = db.Column(db.String(100), unique=True, nullable=True)

# Create DB tables
with app.app_context():
    db.create_all()

# -------------------------
# REGISTER ROUTE
# -------------------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    # Check if email already registered
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"message": "Email already registered"}), 400

    user = User(
        name=data["name"],
        email=data["email"],
        college=data["college"],
        phone=data["phone"],
        password=data["password"]  # (later you will hash this!)
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registration successful!"})

# -------------------------
# NFC LOGIN ROUTE
# -------------------------
@app.route("/login_nfc", methods=["POST"])
def login_nfc():
    data = request.get_json()
    tag_id = data.get("tagId")

    user = User.query.filter_by(nfc_tag=tag_id).first()

    if user:
        return jsonify({"message": f"Welcome back, {user.name}!"})
    else:
        return jsonify({"message": "NFC tag not registered"}), 404

# -------------------------
# BASIC FRONTEND ROUTE
# -------------------------
@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
