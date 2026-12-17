# Customer Segmentation using K-Means

Project 3, ML Algorithms and Model Building (L&T EduTech)

A web app that takes a customer's income, spend and number of purchases, and predicts which of four segments they belong to: Budget, Deal Seekers, Loyal Regulars or Premium.

## Folder structure

| Path | Purpose |
|---|---|
| `data/customers.csv` | Dataset: 2,240 grocery customers |
| `train_model.py` | Cleans the data, trains K-Means and saves the model |
| `model/` | Saved model and segment summary, created by `train_model.py` |
| `app.py` | Flask web app |
| `templates/index.html` | Web page |
| `public/` | CSS and JavaScript for the page (served via CDN on Vercel) |
| `vercel.json` | Vercel deployment configuration |
| `requirements.txt` | Python packages needed |
| `LT_Project3_Customer_Segmentation.ipynb` | Full analysis: EDA, choosing K, PCA and insights |

## Run on your computer

```
pip install -r requirements.txt
python train_model.py
python app.py
```

Then open http://127.0.0.1:5000

## Host on Vercel

1. Push this folder to a Git repository (with `app.py`, `vercel.json`, `requirements.txt`, `model/`, `templates/`, and `public/`).
2. On https://vercel.com choose **Add New... > Project** and import the repository (leave Framework Preset as auto-detected **Flask** / root directory `./`).
3. Click **Deploy** — Vercel installs `requirements.txt`, serves `public/` via CDN, and runs `app.py` as a serverless function.

Or deploy from the CLI with `npm i -g vercel && vercel --prod`.

## Host on Render

1. Push this folder to a GitHub repository, with `app.py` at the top level.
2. On https://render.com choose **New > Web Service** and connect the repository.
3. Use these settings:
   - Build command: `pip install -r requirements.txt && python train_model.py`
   - Start command: `gunicorn app:app`
   - Instance type: Free

## How it works

1. The data is cleaned: repeated records and impossible values are removed, and missing incomes are filled with the median.
2. Income, total spend and total purchases are scaled with `StandardScaler`.
3. K-Means groups the 2,054 remaining customers into 4 clusters. K = 4 is the elbow point (silhouette score 0.40).
4. The clusters are named in order of average spend.
5. For a new customer, the app applies the same scaling and returns the nearest cluster.

## Data source

https://github.com/nailson/ifood-data-business-analyst-test
