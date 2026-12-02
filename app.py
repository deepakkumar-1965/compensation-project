from flask import Flask, render_template, request, jsonify
import os, json
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "employee_compensation_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "compensation_model.joblib")
METRICS_PATH = os.path.join(BASE_DIR, "models", "metrics.json")

FEATURES = ["age", "experience_years", "education", "job_role", "location", "performance_rating", "skills_count"]
NUMERIC = ["age", "experience_years", "performance_rating", "skills_count"]
CATEGORICAL = ["education", "job_role", "location"]

def train_model():
    data = pd.read_csv(DATA_PATH)
    X = data[FEATURES]
    y = data["annual_compensation_inr"]
    preprocessor = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("numeric", "passthrough", NUMERIC)
    ])
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(n_estimators=250, random_state=42, min_samples_leaf=2))
    ])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    metrics = {
        "mae": round(float(mean_absolute_error(y_test, predictions)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, predictions))), 2),
        "r2": round(float(r2_score(y_test, predictions)), 4),
        "records": int(len(data))
    }
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)
    return model, metrics

def load_model():
    if not os.path.exists(MODEL_PATH):
        return train_model()
    model = joblib.load(MODEL_PATH)
    try:
        with open(METRICS_PATH) as f:
            metrics = json.load(f)
    except Exception:
        model, metrics = train_model()
    return model, metrics

app = Flask(__name__)
model, metrics = load_model()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        payload = request.get_json(force=True)
        row = {
            "age": int(payload["age"]),
            "experience_years": int(payload["experience_years"]),
            "education": payload["education"],
            "job_role": payload["job_role"],
            "location": payload["location"],
            "performance_rating": int(payload["performance_rating"]),
            "skills_count": int(payload["skills_count"])
        }
        if not 18 <= row["age"] <= 65: raise ValueError("Age must be between 18 and 65.")
        if not 0 <= row["experience_years"] <= 45: raise ValueError("Experience must be between 0 and 45 years.")
        if not 1 <= row["performance_rating"] <= 5: raise ValueError("Performance rating must be 1 to 5.")
        if not 1 <= row["skills_count"] <= 30: raise ValueError("Skills count must be 1 to 30.")
        prediction = float(model.predict(pd.DataFrame([row], columns=FEATURES))[0])
        return jsonify({"success": True, "prediction": round(prediction), "monthly_prediction": round(prediction / 12), "currency": "INR"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400

@app.route("/api/summary")
def summary():
    data = pd.read_csv(DATA_PATH)
    by_role = data.groupby("job_role")["annual_compensation_inr"].mean().sort_values(ascending=False)
    return jsonify({
        "metrics": metrics,
        "total_employees": int(len(data)),
        "average_compensation": round(float(data["annual_compensation_inr"].mean())),
        "average_monthly_compensation": round(float(data["annual_compensation_inr"].mean()) / 12),
        "role_labels": by_role.index.tolist(),
        "role_values": [round(float(x)) for x in by_role.values]
    })

@app.route("/api/history", methods=["GET", "POST"])
def history():
    path = os.path.join(BASE_DIR, "data", "prediction_history.csv")
    columns = ["created_at","job_role","experience_years","location","prediction"]
    if request.method == "POST":
        payload = request.get_json(force=True)
        from datetime import datetime
        record = pd.DataFrame([{
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "job_role": payload.get("job_role",""),
            "experience_years": payload.get("experience_years",""),
            "location": payload.get("location",""),
            "prediction": payload.get("prediction","")
        }])
        record.to_csv(path, mode="a", header=not os.path.exists(path), index=False)
        return jsonify({"success": True})
    if not os.path.exists(path): return jsonify([])
    return jsonify(pd.read_csv(path).fillna("").tail(30).iloc[::-1].to_dict(orient="records"))

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
