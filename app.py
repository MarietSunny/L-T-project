"""Flask web app that predicts a customer's segment.

Run with:  python app.py   then open http://127.0.0.1:5000
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE = Path(__file__).resolve().parent
model = joblib.load(BASE / "model" / "segmentation_model.pkl")
summary = json.loads((BASE / "model" / "segment_summary.json").read_text())

FEATURES = ["Income", "Total_Spend", "Total_Purchases"]
# Form field -> (label, highest accepted value)
FIELDS = {
    "income": ("Yearly income", 170000),
    "spend": ("Total spend", 2600),
    "purchases": ("Number of purchases", 35),
}
ADVICE = {
    "Budget": ("Turn visits into orders at low cost",
               "Low-price starter packs and family offers on the website."),
    "Deal Seekers": ("Increase order size",
                     "Web coupons and limited-time offers with a minimum order value."),
    "Loyal Regulars": ("Raise spend per order",
                       "Loyalty points, product bundles and rewards for spending a little more."),
    "Premium": ("Keep them",
                "Catalogue offers on wine and meat, and early access to new products. Avoid heavy discounts."),
}

app = Flask(__name__, static_folder="public", static_url_path="")


@app.route("/")
def home():
    return render_template("index.html", summary=summary)


@app.route("/predict", methods=["POST"])
def predict():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error="Send the customer details as JSON."), 400

    values = []
    for field, (label, highest) in FIELDS.items():
        try:
            value = float(body.get(field))
        except (TypeError, ValueError):
            return jsonify(error=f"{label} must be a number."), 400
        if not 0 <= value <= highest:
            return jsonify(error=f"{label} must be between 0 and {highest:,}."), 400
        values.append(value)

    customer = pd.DataFrame([values], columns=FEATURES)
    scaled = model["scaler"].transform(customer)
    cluster = int(model["kmeans"].predict(scaled)[0])
    distances = model["kmeans"].transform(scaled)[0]
    name = model["names"][cluster]
    details = next(s for s in summary["segments"] if s["name"] == name)
    goal, action = ADVICE[name]
    name_to_cluster = {seg_name: cid for cid, seg_name in model["names"].items()}
    clusters = sorted(
        [
            {
                "cluster": int(name_to_cluster[s["name"]]),
                "name": s["name"],
                "distance": round(float(distances[name_to_cluster[s["name"]]]), 3),
                "avg_income": s["avg_income"],
                "avg_spend": s["avg_spend"],
                "avg_purchases": s["avg_purchases"],
                "assigned": name_to_cluster[s["name"]] == cluster,
            }
            for s in summary["segments"]
        ],
        key=lambda item: item["distance"],
    )
    return jsonify(
        cluster=cluster,
        segment=name,
        distance=round(float(distances[cluster]), 3),
        goal=goal,
        action=action,
        customer_share=details["customer_share"],
        spend_share=details["spend_share"],
        clusters=clusters,
    )


if __name__ == "__main__":
    app.run()
