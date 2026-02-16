from flask import Flask, render_template, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from models import db, User, Message
from datetime import datetime

app = Flask(__name__)

# Config
app.config["JWT_SECRET_KEY"] = "jwt-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chat.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Init
db.init_app(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)
CORS(app)

with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "User already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
    new_user = User(username=username, password=hashed_password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=username)
    return jsonify({"access_token": token}), 200


@app.route("/send", methods=["POST"])
@jwt_required()
def send_message():
    data = request.json
    message_text = data.get("message")
    username = get_jwt_identity()

    msg = Message(
        username=username,
        message=message_text,
        timestamp=datetime.utcnow()
    )

    db.session.add(msg)
    db.session.commit()

    return jsonify({"message": "Message sent"}), 200


@app.route("/messages")
@jwt_required()
def get_messages():
    messages = Message.query.order_by(Message.timestamp).all()

    output = []
    for msg in messages:
        output.append({
            "username": msg.username,
            "message": msg.message,
            "time": msg.timestamp.strftime("%H:%M:%S")
        })

    return jsonify(output)

if __name__ == "__main__":
    app.run(debug=True)
