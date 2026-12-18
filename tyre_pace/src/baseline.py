from pathlib import Path
import sqlite3
import pandas as pd
import argparse
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.base import clone
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

parser = argparse.ArgumentParser()
parser.add_argument("--db", required=True, type=Path)
args = parser.parse_args()
project_dir = Path(__file__).resolve().parent.parent
sql_path = project_dir / "sql" / "extract_training_pairs.sql"
sql = sql_path.read_text(encoding="utf-8")
db_path = args.db.resolve()
conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
pairs = pd.read_sql_query(sql, conn)
conn.close()
pairs_2025 = pairs.loc[pairs["season"] == "2025"].copy()
dates = pairs_2025["event_date"]
test_pairs = pairs_2025.loc[dates >= "2025-11-09"].copy()
print(f"Test pairs: {len(test_pairs)}")
train_pairs = pairs_2025.loc[dates < "2025-09-21"].copy()
print("Train races:", train_pairs["event_id"].nunique())
print("Train pairs:", len(train_pairs))
validation_pairs = pairs_2025.loc[(dates >= "2025-09-21") & (dates < "2025-11-09")].copy()
print("Validation races:", validation_pairs["event_id"].nunique())
print("Validation pairs:", len(validation_pairs))

validation_pairs["absolute_error"] = (validation_pairs["next_lap_time"] - validation_pairs["lap_time"]).abs()

feature_columns = ["lap_time", "lap_number", "tyre_life", "compound"]

model_train = train_pairs.dropna(subset=feature_columns)
model_validation = validation_pairs.dropna(subset=feature_columns)

X_train = model_train[feature_columns]
Y_train = model_train["next_lap_time"]


preprocessor = ColumnTransformer([("compoud_checker", OneHotEncoder(handle_unknown="ignore"), ["compound"])], remainder="passthrough",)

model = make_pipeline(preprocessor, LinearRegression())
model.fit(X_train, Y_train)
X_validation = model_validation[feature_columns]
validation_predictions = model.predict(X_validation)

reg_mae = (model_validation["next_lap_time"] - validation_predictions).abs().mean()
print(f"Regression MAE: {reg_mae}")
baseline_mae = (model_validation["next_lap_time"] - model_validation["lap_time"]).abs().mean()
print(f"Current-lap validation MAE: {baseline_mae:.6f} seconds")

model_validation = model_validation.assign(regression_error = (model_validation["next_lap_time"] - validation_predictions).abs())

tree_model = make_pipeline(clone(preprocessor), DecisionTreeRegressor(max_depth=4, random_state=42))
tree_model.fit(X_train, Y_train)
tree_predictions = tree_model.predict(X_validation)
tree_reg_mae = (model_validation["next_lap_time"] - tree_predictions).abs().mean()
print(f"Tree validation MAE: {tree_reg_mae: .6f}")

forest_model = make_pipeline(clone(preprocessor), RandomForestRegressor(n_estimators=100, max_depth=4, random_state=42),)
forest_model.fit(X_train, Y_train)
forest_predictions = forest_model.predict(X_validation)
forest_mae = (model_validation["next_lap_time"] - forest_predictions).abs().mean()
print(f"Forest validation MAE: {forest_mae: .6f}")
y_train_delta = model_train["next_lap_time"] - model_train["lap_time"]
delta_forest = clone(forest_model)
delta_forest.fit(X_train, y_train_delta)
predicted_deltas = delta_forest.predict(X_validation)
delta_forest_predictions = X_validation["lap_time"] + predicted_deltas
delta_forest_mae = (model_validation["next_lap_time"] - delta_forest_predictions).abs().mean()
print(f"Delta Forest validation MAE: {delta_forest_mae: .6f}")
model_validation = model_validation.assign(delta_forest_error = (model_validation["next_lap_time"] - delta_forest_predictions).abs())
race_mae = model_validation.groupby("event_name")[["absolute_error", "regression_error", "delta_forest_error"]].mean()
print(race_mae.round(6))

model_test = test_pairs.dropna(subset=feature_columns).copy()
X_test = model_test[feature_columns]

test_predictions = X_test["lap_time"] + delta_forest.predict(X_test)
test_forest_mae = (model_test["next_lap_time"] - test_predictions).abs().mean()
test_baseline_mae = (model_test["next_lap_time"] - model_test["lap_time"]).abs().mean()
print(f"Test forest MAE: {test_forest_mae}")
print(f"Test baseline MAE: {test_baseline_mae}")
model_test = model_test.assign(delta_forest_error = (model_test["next_lap_time"] - test_predictions).abs(), baseline_error = (model_test["next_lap_time"] - model_test["lap_time"]).abs())
race_mae = model_test.groupby("event_name")[["baseline_error", "delta_forest_error"]].mean()
print(race_mae.round(6))