"""Load the formatted laptop workbook into the catalog table."""

from datetime import date, datetime
from pathlib import Path
import re
from urllib.parse import quote_plus

import pandas as pd
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from market.models import Laptop


class Command(BaseCommand):
    """Import priced rows from the workbook's Laptops sheet."""

    help = "Import laptop catalog rows from the formatted .xlsx workbook."

    def add_arguments(self, parser):
        parser.add_argument("workbook", help="Path to Laptops_719_Formatted.xlsx")

    @transaction.atomic
    def handle(self, *args, **options):
        workbook_path = Path(options["workbook"])
        if not workbook_path.is_file():
            raise CommandError(f"Workbook not found: {workbook_path}")

        try:
            frame = pd.read_excel(workbook_path, sheet_name="Laptops", engine="openpyxl")
        except Exception as error:
            raise CommandError(f"Could not read the Laptops sheet: {error}") from error

        if "Laptop Name" not in frame.columns or "Brand" not in frame.columns:
            raise CommandError("The workbook does not have the expected laptop columns.")

        created = updated = skipped_without_price = 0
        for sheet_row, source in enumerate(frame.to_dict("records"), start=2):
            # Pandas represents blank spreadsheet cells as NaN; show them as blank.
            as_text = lambda value: "" if pd.isna(value) else str(value).strip()
            price_value = source.get("Price (INR)")
            if pd.isna(price_value) or not str(price_value).strip():
                skipped_without_price += 1
                continue

            # Keep every non-empty source column on the laptop details page.
            raw_specs = {}
            for column, value in source.items():
                if pd.isna(value):
                    continue
                if isinstance(value, (datetime, date)):
                    value = value.isoformat()
                elif hasattr(value, "item"):
                    value = value.item()
                raw_specs[column] = value

            ram_match = re.search(r"\d+", as_text(source.get("RAM")))
            storage_text = as_text(source.get("Storage"))
            storage_match = re.search(r"(\d+(?:\.\d+)?)\s*(TB|GB)?", storage_text, re.IGNORECASE)
            screen_match = re.search(r"\d+(?:\.\d+)?", as_text(source.get("Screen Size")))
            checked_date = source.get("Price Checked Date")
            if pd.isna(checked_date):
                checked_date = None
            elif isinstance(checked_date, pd.Timestamp):
                checked_date = checked_date.date()
            elif isinstance(checked_date, datetime):
                checked_date = checked_date.date()

            other_features = as_text(source.get("Other Feature"))
            gpu_match = re.search(
                r"(?:NVIDIA\s+)?(?:GeForce\s+)?(?:RTX|GTX|MX)\s*\d{3,4}(?:\s*\([^|)]*\))?"
                r"|(?:AMD\s+)?Radeon\s+RX\s*\d{3,4}[A-Z]*(?:\s*\([^|)]*\))?"
                r"|Intel\s+Arc\s+[A-Z]?\d{3,4}",
                other_features,
                re.IGNORECASE,
            )
            if gpu_match:
                gpu = gpu_match.group(0).strip()
            else:
                generic_gpu = re.search(r"GPU:\s*([^|]+)", other_features, re.IGNORECASE)
                gpu = generic_gpu.group(1).strip() if generic_gpu else ""

            # Convert the spreadsheet's text sizes to the numeric units Finder filters use.
            ram_gb = int(ram_match.group(0)) if ram_match else None
            storage_gb = None
            if storage_match:
                size = float(storage_match.group(1))
                unit = (storage_match.group(2) or "GB").upper()
                storage_gb = int(round(size * (1000 if unit == "TB" else 1)))
                # Keep the raw workbook cell below, but don't index impossible laptop SSD sizes.
                if storage_gb > 32000:
                    storage_gb = None

            price_inr = None if pd.isna(price_value) else int(round(float(price_value)))
            screen_inches = float(screen_match.group(0)) if screen_match else None
            memory_type = as_text(source.get("Memory Type")) or "Not listed"
            price_source = as_text(source.get("Price Source"))

            defaults = {
                "name": as_text(source["Laptop Name"]),
                "brand": as_text(source["Brand"]),
                "series": as_text(source.get("Series")),
                "product_model": as_text(source.get("Model")),
                "processor": as_text(source.get("Processor")),
                "ram_gb": ram_gb,
                "memory_type": memory_type[:60],
                "storage_gb": storage_gb,
                "gpu": gpu[:120],
                "screen_inches": screen_inches,
                "price_inr": price_inr,
                "category": as_text(source.get("Laptop Category")) or "Everyday",
                "purpose": as_text(source.get("Purpose")),
                "image_url": as_text(source.get("Image URL")),
                "product_url": f"https://www.amazon.in/s?k={quote_plus(as_text(source['Laptop Name']))}",
                "price_source": price_source[:120],
                "price_checked_date": checked_date,
                "description": "",
                "is_demo": False,
                "source_row": sheet_row,
                "dataset_specs": raw_specs,
            }

            _, was_created = Laptop.objects.update_or_create(source_row=sheet_row, defaults=defaults)
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(
            f"Imported {created + updated} priced workbook rows ({created} new, {updated} refreshed); "
            f"skipped {skipped_without_price} rows without a price."
        ))
