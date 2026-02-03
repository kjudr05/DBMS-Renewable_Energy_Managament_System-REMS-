from flask import Flask, request, jsonify
from flask_cors import CORS
import random

from email_service import send_otp_email
from otp_store import save_otp, verify_otp

app = Flask(__name__)
CORS(app)

@app.route("/send-otp", methods=["POST"])
def send_otp():
    email = request.json.get("email")
    if not email:
        return jsonify({"error": "Email required"}), 400

    otp = str(random.randint(100000, 999999))
    save_otp(email, otp)
    send_otp_email(email, otp)

    return jsonify({"message": "OTP sent"})

@app.route("/verify-otp", methods=["POST"])
def verify():
    email = request.json.get("email")
    otp = request.json.get("otp", "").strip()


    if verify_otp(email, otp):
        return jsonify({"success": True})

    return jsonify({"success": False}), 401

if __name__ == "__main__":
    app.run(port=5000, debug=False, use_reloader=False)
