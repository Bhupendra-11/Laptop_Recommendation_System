"""Load the Finder's trained model bundles once when Django starts."""

import logging
from pathlib import Path

# These packages are optional so the website still starts without ML support.
try:
    import joblib
    import pandas as pd
    from sklearn.neighbors import NearestNeighbors
    from sklearn.preprocessing import MinMaxScaler
except ImportError:
    joblib = None
    pd = None
    NearestNeighbors = None
    MinMaxScaler = None

logger = logging.getLogger(__name__)
project_root = Path(__file__).resolve().parent.parent
model_locations = {
    "price": (
        project_root / "price_model.pkl",
        project_root / "ml_models" / "price_model.pkl",
        project_root / "ml_models" / "laptop_price_model.pkl",
    ),
    "purpose": (
        project_root / "purpose_model.pkl",
        project_root / "ml_models" / "purpose_model.pkl",
    ),
}

# Load the artifacts produced by train_models.py; the Finder still works without them.
model_bundles = {}
if joblib is not None and pd is not None:
    for model_name, paths in model_locations.items():
        model_file = next((path for path in paths if path.is_file()), None)
        if model_file is None:
            continue
        try:
            saved_model = joblib.load(model_file)
            if isinstance(saved_model, dict):
                estimator = saved_model.get("model")
                model_features = saved_model.get("features")
            else:
                estimator = saved_model
                model_features = getattr(estimator, "feature_names_in_", None)

            if estimator is not None and model_features is not None and hasattr(estimator, "predict"):
                model_bundles[model_name] = estimator, tuple(model_features)
            else:
                logger.warning("The %s model file has no estimator or feature names.", model_name)
        except Exception:
            logger.exception("Could not load the %s model from %s", model_name, model_file)

price_model_bundle = model_bundles.get("price")
purpose_model_bundle = model_bundles.get("purpose")
