from dotenv import load_dotenv
load_dotenv()

import os
import jwt
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, request, jsonify
from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from models import db, User
from crypto_engine import encrypt
from memory_engine import build_memory, search


# ----------------- Flask App Setup -----------------
app = Flask(__name__)

# Rate Limiter
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"]
)

# ----------------- CONFIG -----------------

# Database (SQLite – Railway compatible)
db_path = os.environ.get("DATABASE_PATH", "myvault.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ✅ JWT Secret Key (IMPORTANT)
app.config["SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("JWT_SECRET_KEY is not set in environment variables")

# Init extensions
db.init_app(app)
bcrypt = Bcrypt(app)

# Upload folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ----------------- TOKEN DECORATOR -----------------
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            token = auth_header.split(" ")[1] if " " in auth_header else auth_header

        if not token:
            return jsonify({"error": "Token missing"}), 401

        try:
            data = jwt.decode(
                token,
                app.config["SECRET_KEY"],
                algorithms=["HS256"]
            )
            current_user = User.query.get(data["user_id"])
            if not current_user:
                return jsonify({"error": "User not found"}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except Exception:
            return jsonify({"error": "Invalid token"}), 401

        return f(current_user, *args, **kwargs)
    return decorated


# ----------------- ROUTES -----------------

@app.route("/")
def home():
    return "MyVault AI backend is running."


# --------- REGISTER ---------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "User already exists"}), 400

    hashed = bcrypt.generate_password_hash(password).decode("utf-8")
    user = User(email=email, password=hashed)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"})


# --------- LOGIN ---------
@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = jwt.encode(
        {
            "user_id": user.id,
            "exp": datetime.utcnow() + timedelta(hours=24)
        },
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({"token": token})


# --------- UPLOAD FILE ---------
@app.route("/upload", methods=["POST"])
@token_required
def upload(current_user):
    if "file" not in request.files:
        return jsonify({"error": "File missing"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    filename = f"{current_user.id}_{file.filename}"
    path = os.path.join(UPLOAD_FOLDER, filename)

    raw_data = file.read()
    encrypted_data = encrypt(raw_data)

    with open(path, "wb") as f:
        f.write(encrypted_data)

    # rebuild vector memory
    build_memory()

    return jsonify({
        "message": "Encrypted file uploaded successfully",
        "filename": filename
    })


# --------- ASK QUESTION ---------
@app.route("/ask", methods=["POST"])
@token_required
@limiter.limit("30 per hour")
def ask(current_user):
    data = request.get_json(silent=True)
    if not data or "query" not in data:
        return jsonify({"error": "Query field is required"}), 400

    query = data["query"]
    answer = search(query)

    return jsonify({"answer": answer})


# ----------------- RUN APP -----------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
