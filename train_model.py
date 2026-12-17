"""Train the K-Means customer segmentation model and save it to the model folder.

Run with:  python train_model.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "customers.csv"
MODEL_FILE = BASE / "model" / "segmentation_model.pkl"
SUMMARY_FILE = BASE / "model" / "segment_summary.json"

PRODUCTS = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
CHANNELS = ["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
FEATURES = ["Income", "Total_Spend", "Total_Purchases"]
SEGMENTS = ["Budget", "Deal Seekers", "Loyal Regulars", "Premium"]  # lowest to highest spend


def load_and_clean():
    df = pd.read_csv(DATA_FILE)
    df = df.drop_duplicates(subset=df.columns.drop("ID")).copy()
    df["Income"] = df["Income"].fillna(df["Income"].median())
    df = df[(df["Income"] < 200000) & (df["Year_Birth"] > 1930)].reset_index(drop=True)
    df["Total_Spend"] = df[PRODUCTS].sum(axis=1)
    df["Total_Purchases"] = df[CHANNELS].sum(axis=1)
    return df


def main():
    data = load_and_clean()

    scaler = StandardScaler()
    X = scaler.fit_transform(data[FEATURES])
    kmeans = KMeans(n_clusters=len(SEGMENTS), random_state=42, n_init=10)
    data["Cluster"] = kmeans.fit_predict(X)

    # Cluster numbers are random, so name them in order of average spend
    order = data.groupby("Cluster")["Total_Spend"].mean().sort_values().index
    names = {int(cluster): SEGMENTS[i] for i, cluster in enumerate(order)}
    data["Segment"] = data["Cluster"].map(names)

    summary = []
    for name in SEGMENTS:
        group = data[data["Segment"] == name]
        summary.append({
            "name": name,
            "customers": len(group),
            "customer_share": round(len(group) / len(data) * 100),
            "spend_share": round(group["Total_Spend"].sum() / data["Total_Spend"].sum() * 100),
            "avg_income": round(group["Income"].mean()),
            "avg_spend": round(group["Total_Spend"].mean()),
            "avg_purchases": round(float(group["Total_Purchases"].mean()), 1),
            "campaign_response": round(group["Response"].mean() * 100),
        })
    sample = data.sample(700, random_state=1)
    points = [[int(a), int(b), SEGMENTS.index(s)]
              for a, b, s in zip(sample["Income"], sample["Total_Spend"], sample["Segment"])]

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump({"scaler": scaler, "kmeans": kmeans, "names": names}, MODEL_FILE)
    SUMMARY_FILE.write_text(json.dumps({"total": len(data), "segments": summary, "points": points}))

    print("Customers used:", len(data))
    print("Silhouette score:", round(silhouette_score(X, data["Cluster"]), 3))
    print(data["Segment"].value_counts().reindex(SEGMENTS).to_string())
    print("Saved:", MODEL_FILE.name, "and", SUMMARY_FILE.name)


if __name__ == "__main__":
    main()
