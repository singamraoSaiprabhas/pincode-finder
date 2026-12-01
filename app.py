import csv
import os
import re
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Match these to the exact headers in your data.gov.in pincodes.csv
CSV_FILENAME = "pincodes.csv"
COL_PINCODE = "pincode"
COL_REGION = "regionname"
COL_CITY = "district"
COL_STATE = "statename"

# Strict ASCII 6-digit Indian PIN code (first digit is always 1-9)
PIN_PATTERN = re.compile(r"^[1-9][0-9]{5}$")
PINCODE_DATA = {}


def load_pincodes():
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CSV_FILENAME)
    if not os.path.exists(csv_path):
        app.logger.warning("Dataset file not found: %s", CSV_FILENAME)
        return

    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pin = (row.get(COL_PINCODE) or "").strip()
            if PIN_PATTERN.match(pin) and pin not in PINCODE_DATA:
                PINCODE_DATA[pin] = {
                    "pincode": pin,
                    "region": (row.get(COL_REGION) or "N/A").strip() or "N/A",
                    "city": (row.get(COL_CITY) or "N/A").strip() or "N/A",
                    "state": (row.get(COL_STATE) or "N/A").strip() or "N/A",
                }

    app.logger.info("Loaded %d PIN codes.", len(PINCODE_DATA))


load_pincodes()


@app.after_request
def add_security_headers(response):
    # Strict CSP with zero 'unsafe-inline' (works because CSS & JS live in /static)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none';"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html", total_records=f"{len(PINCODE_DATA):,}")


@app.route("/api/pincode/<pin>", methods=["GET"])
def lookup_pincode(pin):
    cleaned = pin.strip()
    if not PIN_PATTERN.match(cleaned):
        return jsonify({"error": "Enter a valid 6-digit Indian PIN code."}), 400

    result = PINCODE_DATA.get(cleaned)
    if not result:
        return jsonify({"error": "PIN code not found in directory."}), 404

    return jsonify(result), 200


@app.errorhandler(404)
def handle_not_found(_err):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Endpoint not found."}), 404
    return render_template("index.html", total_records=f"{len(PINCODE_DATA):,}"), 404


@app.errorhandler(405)
def handle_method_not_allowed(_err):
    return jsonify({"error": "Method not allowed."}), 405


@app.errorhandler(500)
def handle_server_error(_err):
    return jsonify({"error": "An unexpected server error occurred."}), 500


if __name__ == "__main__":
    # Never hardcode debug=True; enable locally only via environment variable if needed
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=debug_mode)