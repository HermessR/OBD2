import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import joblib
import os

MODEL_PATH = "ml_model.pkl"

# Features used by the model
FEATURE_NAMES = ["rpm", "engine_load", "coolant_temp"]

def train_if_needed():
    if not os.path.exists(MODEL_PATH):
        # Dummy training data
        X = np.array([
            [1000, 20, 70],
            [2000, 40, 85],
            [3000, 60, 90],
            [4000, 80, 110],
            [5000, 95, 120]
        ])
        y = np.array([20, 40, 60, 80, 95])  # car status scores

        # Train three models
        linear = LinearRegression()
        forest = RandomForestRegressor(n_estimators=100, random_state=42)
        gradient = GradientBoostingRegressor(n_estimators=100, random_state=42)

        linear.fit(X, y)
        forest.fit(X, y)
        gradient.fit(X, y)

        # Save all models in a dict
        models = {
            "linear": linear,
            "forest": forest,
            "gradient": gradient
        }
        joblib.dump(models, MODEL_PATH)

# Load models
train_if_needed()
models = joblib.load(MODEL_PATH)

def extract_features(obd_data):
    return np.array([[obd_data.get(name, 0) for name in FEATURE_NAMES]])

def predict_status_score(data):
    """
    Predict car status score using ensemble (Linear + RandomForest + GradientBoosting)
    """
    # Handle nested obd_data
    obd_data = data["obd_data"] if "obd_data" in data else data

    X = extract_features(obd_data)

    # Ensemble: average predictions
    preds = []
    for model in models.values():
        preds.append(model.predict(X)[0])

    score = np.mean(preds)

    # Classification
    if score < 40:
        status = "normal"
    elif score < 70:
        status = "warning"
    else:
        status = "critical"

    return status, int(score)
