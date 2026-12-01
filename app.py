import csv
import os
from flask import Flask, jsonify, render_template

app = Flask(__name__)

# Update these to match the exact column names in your CSV
CSV_FILENAME = "pincodes.csv"
COL_PINCODE = "pincode"
COL_REGION = "regionname"
COL_CITY = "district"
COL_STATE = "statename"
PINCODE_DATA = {}


def load_pincodes():
    csv_path = os.path.join(os.path.dirname(__file__), CSV_FILENAME)
    if not os.path.exists(csv_path):
        print(f"Warning: {CSV_FILENAME} not found.")
        return

    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pin = str(row.get(COL_PINCODE, "")).strip()
            if pin and pin not in PINCODE_DATA:
                PINCODE_DATA[pin] = {
                    "pincode": pin,
                    "region": row.get(COL_REGION, "N/A").strip(),
                    "city": row.get(COL_CITY, "N/A").strip(),
                    "state": row.get(COL_STATE, "N/A").strip(),
                }

    print(f"Loaded {len(PINCODE_DATA)} PIN codes.")
    
# Load data once when the server starts
load_pincodes()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/pincode/<pin>")
def lookup_pincode(pin):
    pin = pin.strip()
    if not (pin.isdigit() and len(pin) == 6):
        return jsonify({"error": "Please enter a valid 6-digit Indian PIN code."}), 400

    result = PINCODE_DATA.get(pin)
    if not result:
        return jsonify({"error": f"PIN code {pin} not found."}), 404

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)