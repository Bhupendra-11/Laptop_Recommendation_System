"""Train the Finder's price and suitable-use models from the laptop workbook."""

import argparse
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
from sklearn.model_selection import (
    GroupKFold,
    StratifiedGroupKFold,
    cross_val_score,
)
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_DIR = Path(__file__).resolve().parent
FEATURES = ["brand", "processor", "ram_gb", "storage_gb", "screen_inches", "gpu", "memory_type"]
PURPOSE_FEATURES = FEATURES + ["price_inr"]
NUMERIC_FEATURES = {"ram_gb", "storage_gb", "screen_inches", "price_inr"}
GPU_PATTERN = re.compile(
    r"(?:NVIDIA\s+)?(?:GeForce\s+)?(?:RTX|GTX|MX)\s*\d{3,4}(?:\s*\([^|)]*\))?"
    r"|(?:AMD\s+)?Radeon\s+RX\s*\d{3,4}[A-Z]*(?:\s*\([^|)]*\))?"
    r"|Intel\s+Arc\s+[A-Z]?\d{3,4}",
    re.IGNORECASE,
)


def first_number(value, unit_scale=False):
    """Read the first size/measurement, converting TB to the app's GB units."""
    if pd.isna(value):
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s*(TB|GB)?", str(value), re.IGNORECASE)
    if not match:
        return None
    number = float(match.group(1))
    if unit_scale and (match.group(2) or "GB").upper() == "TB":
        number *= 1000
    return number


def extract_gpu(other_features):
    """Use the same GPU text extraction as the workbook import command."""
    text = "" if pd.isna(other_features) else str(other_features)
    match = GPU_PATTERN.search(text)
    if match:
        return match.group(0).strip()
    match = re.search(r"GPU:\s*([^|]+)", text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def clean_text(value):
    if pd.isna(value) or not str(value).strip():
        return None
    return str(value).strip()


def prepare_data(workbook):
    """Read the labeled columns and turn key specs into model-ready values."""
    frame = pd.read_excel(workbook, sheet_name="Laptops")
    required = {"Brand", "Processor", "RAM", "Storage", "Screen Size", "Memory Type", "Other Feature", "Price (INR)", "Purpose"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError("Workbook is missing required columns: " + ", ".join(sorted(missing)))

    features = pd.DataFrame({
        "laptop_name": frame["Laptop Name"].map(clean_text),
        "brand": frame["Brand"].map(clean_text),
        "processor": frame["Processor"].map(clean_text),
        "ram_gb": frame["RAM"].map(first_number),
        "storage_gb": frame["Storage"].map(lambda value: first_number(value, unit_scale=True)),
        "screen_inches": frame["Screen Size"].map(first_number),
        "gpu": frame["Other Feature"].map(extract_gpu),
        "memory_type": frame["Memory Type"].map(clean_text),
        "price_inr": pd.to_numeric(frame["Price (INR)"], errors="coerce"),
    })
    price_rows = features[features["price_inr"].notna()].copy()
    purpose_rows = features.assign(purpose=frame["Purpose"].map(clean_text)).dropna(subset=["purpose"]).copy()
    return price_rows, purpose_rows


def make_pipeline(estimator, features):
    """Fill missing values, scale numbers, and encode text for each algorithm."""
    numeric = [name for name in features if name in NUMERIC_FEATURES]
    categorical = [name for name in features if name not in NUMERIC_FEATURES]
    prepare = ColumnTransformer([
        ("numbers", Pipeline([
            ("fill", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]), numeric),
        ("words", Pipeline([
            ("fill", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), categorical),
    ])
    return Pipeline([("prepare", prepare), ("model", estimator)])


def choose_model(name, candidates, features, X_train, y_train, groups, cv, score_name, higher_is_better):
    """Compare candidate algorithms with cross-validation on training data."""
    scores = []
    for model_name, estimator in candidates.items():
        pipeline = make_pipeline(estimator, features)
        fold_scores = cross_val_score(
            pipeline, X_train, y_train, groups=groups, cv=cv, scoring=score_name, n_jobs=-1,
        )
        score = float(fold_scores.mean()) if higher_is_better else -float(fold_scores.mean())
        metric_label = "CV MAE rupees" if score_name == "neg_mean_absolute_error" else "CV macro-F1"
        print(f"{name} {model_name}: {score:.3f} ({metric_label})")
        scores.append((score, model_name, estimator))

    best_score, best_name, best_estimator = max(scores) if higher_is_better else min(scores)
    return best_name, best_score, make_pipeline(best_estimator, features)


def main():
    parser = argparse.ArgumentParser(description="Train the 11Laptops Finder models.")
    parser.add_argument("workbook", type=Path, help="Path to Laptops_719_Formatted.xlsx")
    args = parser.parse_args()
    if not args.workbook.is_file():
        parser.error(f"Workbook not found: {args.workbook}")

    price_rows, purpose_rows = prepare_data(args.workbook)

    X_price = price_rows[FEATURES]
    y_price = price_rows["price_inr"]
    price_groups = price_rows["laptop_name"]
    price_train_index, price_test_index = next(
        GroupKFold(n_splits=5).split(X_price, y_price, groups=price_groups)
    )
    X_price_train, X_price_test = X_price.iloc[price_train_index], X_price.iloc[price_test_index]
    y_price_train, y_price_test = y_price.iloc[price_train_index], y_price.iloc[price_test_index]
    price_groups_train = price_groups.iloc[price_train_index]
    price_candidates = {
        "Median baseline": DummyRegressor(strategy="median"),
        "Linear regression (Ridge)": Ridge(alpha=10.0),
        "KNN regression": KNeighborsRegressor(n_neighbors=7, weights="distance"),
        "Random Forest": RandomForestRegressor(n_estimators=250, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "Extra Trees": ExtraTreesRegressor(n_estimators=250, min_samples_leaf=2, random_state=42, n_jobs=-1),
    }
    best_price_name, best_price_cv, price_model = choose_model(
        "Price", price_candidates, FEATURES, X_price_train, y_price_train, price_groups_train,
        GroupKFold(n_splits=5), "neg_mean_absolute_error", False,
    )
    price_model.fit(X_price_train, y_price_train)
    price_test_prediction = price_model.predict(X_price_test)
    price_metrics = {
        "test_mae_inr": round(float(mean_absolute_error(y_price_test, price_test_prediction)), 2),
        "test_r2": round(float(r2_score(y_price_test, price_test_prediction)), 3),
    }
    price_model.fit(X_price, y_price)
    joblib.dump({
        "model": price_model, "features": FEATURES, "target": "price_inr",
        "best_model": best_price_name, "cv_mae_inr": round(best_price_cv, 2),
        "test_metrics": price_metrics, "trained_rows": len(price_rows),
    }, PROJECT_DIR / "price_model.pkl")

    X_purpose = purpose_rows[PURPOSE_FEATURES]
    y_purpose = purpose_rows["purpose"]
    purpose_groups = purpose_rows["laptop_name"]
    purpose_splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    purpose_train_index, purpose_test_index = next(
        purpose_splitter.split(X_purpose, y_purpose, groups=purpose_groups)
    )
    X_purpose_train, X_purpose_test = X_purpose.iloc[purpose_train_index], X_purpose.iloc[purpose_test_index]
    y_purpose_train, y_purpose_test = y_purpose.iloc[purpose_train_index], y_purpose.iloc[purpose_test_index]
    purpose_groups_train = purpose_groups.iloc[purpose_train_index]
    purpose_candidates = {
        "Most common baseline": DummyClassifier(strategy="most_frequent"),
        "KNN classifier": KNeighborsClassifier(n_neighbors=7, weights="distance"),
        "Random Forest": RandomForestClassifier(n_estimators=250, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1),
        "Naive Bayes": GaussianNB(),
        "Logistic regression": LogisticRegression(max_iter=2000, class_weight="balanced", solver="liblinear"),
    }
    best_purpose_name, best_purpose_cv, purpose_model = choose_model(
        "Purpose", purpose_candidates, PURPOSE_FEATURES, X_purpose_train, y_purpose_train, purpose_groups_train,
        StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=43), "f1_macro", True,
    )
    purpose_model.fit(X_purpose_train, y_purpose_train)
    purpose_test_prediction = purpose_model.predict(X_purpose_test)
    purpose_metrics = {
        "test_accuracy": round(float(accuracy_score(y_purpose_test, purpose_test_prediction)), 3),
        "test_macro_f1": round(float(f1_score(y_purpose_test, purpose_test_prediction, average="macro", zero_division=0)), 3),
    }
    purpose_model.fit(X_purpose, y_purpose)
    joblib.dump({
        "model": purpose_model, "features": PURPOSE_FEATURES, "target": "purpose",
        "best_model": best_purpose_name, "cv_macro_f1": round(best_purpose_cv, 3),
        "test_metrics": purpose_metrics, "trained_rows": len(purpose_rows),
    }, PROJECT_DIR / "purpose_model.pkl")

    print(f"\nSaved price_model.pkl — {best_price_name}, CV MAE ₹{best_price_cv:,.0f}, test {price_metrics}")
    print(f"Saved purpose_model.pkl — {best_purpose_name}, CV macro-F1 {best_purpose_cv:.3f}, test {purpose_metrics}")


if __name__ == "__main__":
    main()
