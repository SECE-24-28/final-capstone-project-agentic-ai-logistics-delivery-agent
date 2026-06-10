import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# ==========================
# LOAD DATASET
# ==========================

df = pd.read_csv("logistics_eta_dataset.csv")

print("Dataset Shape:", df.shape)

# ==========================
# FEATURES & TARGET
# ==========================

X = df.drop("completion_time_minutes", axis=1)

y = df["completion_time_minutes"]

# ==========================
# CATEGORICAL COLUMNS
# ==========================

categorical_features = [
    "traffic_level",
    "area_type"
]

# ==========================
# PREPROCESSOR
# ==========================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)

# ==========================
# MODEL
# ==========================

model = RandomForestRegressor(
    n_estimators=300,
    max_depth=12,
    min_samples_split=8,
    min_samples_leaf=4,
    random_state=42,
    n_jobs=-1
)

# ==========================
# PIPELINE
# ==========================

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", model)
])

# ==========================
# TRAIN TEST SPLIT
# ==========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

# ==========================
# TRAIN
# ==========================

print("\nTraining Started...\n")

pipeline.fit(X_train, y_train)

print("Training Completed\n")

# ==========================
# PREDICTIONS
# ==========================

predictions = pipeline.predict(X_test)

# ==========================
# EVALUATION
# ==========================

mae = mean_absolute_error(
    y_test,
    predictions
)

rmse = mean_squared_error(
    y_test,
    predictions,
    squared=False
)

r2 = r2_score(
    y_test,
    predictions
)

print("========== MODEL RESULTS ==========")

print(f"MAE  : {mae:.2f} minutes")

print(f"RMSE : {rmse:.2f} minutes")

print(f"R²   : {r2:.4f}")

print("===================================")

# ==========================
# SAVE MODEL
# ==========================

joblib.dump(
    pipeline,
    "eta_model.pkl"
)

print("\nModel saved as eta_model.pkl")