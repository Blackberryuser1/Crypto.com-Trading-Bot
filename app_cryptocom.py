import os
from flask import Flask, request, abort, jsonify
from dotenv import load_dotenv

from cryptocom_client import place_cryptocom_order

load_dotenv()
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

app = Flask(__name__)

def validate_payload(payload):
    required = ["side", "symbol", "amount"]
    for field in required:
        if field not in payload:
            return False, f"Missing field: {field}"

    if payload["side"] not in ["buy", "sell"]:
        return False, "Invalid side"

    if not isinstance(payload["symbol"], str) or not payload["symbol"].strip():
        return False, "Invalid symbol"

    try:
        amt = float(payload["amount"])
        if amt <= 0:
            return False, "Amount must be greater than zero"
    except:
        return False, "Amount must be a number"

    return True, "OK"

@app.route("/cryptocom-webhook", methods=["POST"])
def cryptocom_webhook():
    if WEBHOOK_SECRET and request.headers.get("X-Webhook-Secret") != WEBHOOK_SECRET:
        abort(401)

    payload = request.get_json(silent=True) or {}
    is_valid, message = validate_payload(payload)
    if not is_valid:
        return jsonify({"error": message}), 400

    side = payload["side"]
    symbol = payload["symbol"].upper()
    amount = float(payload["amount"])

    try:
        order = place_cryptocom_order(side, symbol, amount)
        return jsonify({"status": "ok", "order": order}), 200
    except Exception:
        return jsonify({"error": "Order failed"}), 500

if __name__ == "__main__":
    port = int(os.getenv("CRYPTOCOM_PORT", "5004"))
    app.run(host="0.0.0.0", port=port, debug=False)