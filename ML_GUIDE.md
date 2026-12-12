# Finder ML guide

## What it predicts

- **Price:** estimates INR from brand, processor, RAM, storage, screen size, graphics and memory type.
- **Purpose:** predicts one of the workbook's five use labels: Basic, Business, Coding, Gaming or Student. It also uses the listed price.
- The existing KNN ranker still sorts the filtered Finder shortlist. These models do not invent missing hardware details or current store prices.

## How to train

```powershell
.\.venv\Scripts\python.exe train_models.py C:\Users\harsh\Downloads\Laptops_719_Formatted.xlsx
```

`train_models.py` reads the `Laptops` sheet, cleans RAM/storage/screen values, fills missing values, and compares a few models. It keeps laptop names out of model inputs and keeps duplicate laptop names together during validation, so the same product does not appear in both training and test data.

It saves the winning pipelines as `price_model.pkl` and `purpose_model.pkl` beside `manage.py`. The full training code is in [train_models.py](train_models.py). Restart Django after training; `market/ml_support.py` loads the files once when the server starts.

## Current run

Using the supplied 719-row workbook:

- **Price:** Random Forest was selected. Grouped cross-validation MAE was about ₹22,624; the separate test split MAE was about ₹24,122 and R² was 0.689. That means the test predictions missed by about ₹24,000 on average in this split.
- **Purpose:** Logistic Regression was selected. Grouped cross-validation macro-F1 was 0.776; test accuracy was 0.784 and macro-F1 was 0.781. Macro-F1 gives each purpose label a fairer share of the score.

The script also compared KNN regression/classification, Extra Trees, Ridge regression, Random Forest, Naive Bayes and simple baselines. It picks each winner by validation score instead of combining algorithms without evidence.

## Limits

There are 676 rows with prices and 719 with purpose labels. Prices are historical workbook values; the model cannot know today's price. Some laptop details are missing, and some laptop names have multiple workbook rows. Grouped validation reduces duplicate-name leakage, but these scores still describe this dataset, not every laptop in the market. Check a seller's current price before buying.

## Decision log

- Keep price estimation and purpose classification as separate models because one predicts a number and the other predicts a label.
- Use only fields also available to the Django Finder at prediction time.
- Compare models with cross-validation, then report a held-out test score; do not choose an algorithm by its name.
- Do not predict every workbook column. Product specs are inputs, while this dataset has useful labels for price and purpose.
