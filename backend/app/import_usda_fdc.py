"""Import an extracted USDA FoodData Central CSV release into KenFit.

Run from backend/:
    python -m app.import_usda_fdc /path/to/extracted/csv --dataset foundation --version 2026-10-v2

Preview without modifying the database:
    python -m app.import_usda_fdc /path/to/extracted/csv --dataset foundation --version 2026-10-v2 --dry-run

Optional localized overrides CSV columns: fdc_id,name_es,aliases,category,category_es,preparation,region,portions_es. Portions_es uses | between portion translations in USDA sequence order.
Aliases are separated with semicolons. Keep source archives and override workbooks outside Git.
"""

import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import delete, select

from app.core.database import SessionLocal
from app.models.nutrition import Food, FoodPortion

DATASETS = {
    "foundation": ("foundation_food", "USDA_FDC_FOUNDATION", "analytical"),
    "sr_legacy": ("sr_legacy_food", "USDA_FDC_SR_LEGACY", "reference"),
    "fndds": ("survey_fndds_food", "USDA_FDC_FNDDS", "calculated"),
}
NUTRIENT_KEYS = {
    "energy (atwater general factors)": "calories_general",
    "energy (atwater specific factors)": "calories_specific",
    "energy": "calories_legacy",
    "protein": "protein_g",
    "carbohydrate, by difference": "carbs_g",
    "total lipid (fat)": "fat_g",
    "fiber, total dietary": "fiber_g",
    "sugars, total including nlea": "sugars_g",
    "fatty acids, total saturated": "saturated_fat_g",
    "sodium, na": "sodium_mg",
    "cholesterol": "cholesterol_mg",
    "potassium, k": "potassium_mg",
    "calcium, ca": "calcium_mg",
    "iron, fe": "iron_mg",
}
OPTIONAL_NUTRIENTS = (
    "fiber_g",
    "sugars_g",
    "saturated_fat_g",
    "sodium_mg",
    "cholesterol_mg",
    "potassium_mg",
    "calcium_mg",
    "iron_mg",
)
CORE_MACROS = ("protein_g", "carbs_g", "fat_g")


def rows(path):
    with path.open(encoding="latin-1", newline="") as handle:
        yield from csv.DictReader(handle)


def load_optional(path, required=True):
    if path.exists():
        return rows(path)
    if required:
        raise FileNotFoundError(f"Missing required USDA file: {path.name}")
    return ()


def number(value):
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_directory", type=Path)
    parser.add_argument("--dataset", choices=DATASETS, required=True)
    parser.add_argument("--version", required=True, help="USDA release label, e.g. 2026-10-v2")
    parser.add_argument(
        "--overrides", type=Path, help="Optional reviewed Spanish aliases and regional metadata CSV"
    )
    parser.add_argument("--batch-size", type=int, default=500)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview insert/update counts without modifying the database",
    )
    args = parser.parse_args()
    if args.batch_size < 1 or args.batch_size > 5000:
        parser.error("--batch-size must be between 1 and 5000")
    if not args.csv_directory.is_dir():
        parser.error(f"CSV directory does not exist: {args.csv_directory}")

    folder = args.csv_directory
    expected_type, source_dataset, quality = DATASETS[args.dataset]
    nutrient_names = {}
    for item in load_optional(folder / "nutrient.csv"):
        key = NUTRIENT_KEYS.get((item.get("name") or "").strip().casefold())
        unit = (item.get("unit_name") or "").upper()
        if key and (
            (key.startswith("calories_") and unit == "KCAL")
            or (not key.startswith("calories_") and unit in ("G", "MG"))
        ):
            nutrient_names[item["id"]] = key

    categories = {
        item["id"]: item.get("description")
        for item in load_optional(folder / "food_category.csv", required=False)
    }
    portions = {}
    portion_file = folder / "food_portion.csv"
    has_portion_source = portion_file.is_file()
    for item in load_optional(portion_file, required=False):
        grams = number(item.get("gram_weight"))
        fdc_id = str(item.get("fdc_id") or "").strip()
        if grams and grams > 0 and fdc_id:
            portions.setdefault(fdc_id, []).append({
                "source_portion_id": str(item.get("id") or "").strip() or None,
                "name": (item.get("portion_description") or item.get("modifier") or "USDA portion").strip()[:150],
                "grams": grams, "sequence": number(item.get("seq_num")) or 999999,
            })
    for values in portions.values():
        values.sort(key=lambda value: value["sequence"])

    overrides = {}
    if args.overrides:
        for item in rows(args.overrides):
            fdc_id = str(item.get("fdc_id") or "").strip()
            if fdc_id:
                overrides[fdc_id] = {
                    "aliases": [
                        x.strip()
                        for x in (item.get("aliases") or "").split(";")
                        if x.strip()
                    ],
                    "name_es": (item.get("name_es") or "").strip() or None,
                    "category_es": (item.get("category_es") or "").strip() or None,
                    "portions_es": [
                        x.strip()
                        for x in (item.get("portions_es") or "").split("|")
                    ],
                    "category": (item.get("category") or "").strip() or None,
                    "preparation": (item.get("preparation") or "").strip() or None,
                    "region": (item.get("region") or "").strip() or None,
                }

    foods = {}
    for item in load_optional(folder / "food.csv"):
        if (item.get("data_type") or "").strip().casefold() != expected_type:
            continue
        fdc_id = str(item.get("fdc_id") or "").strip()
        name = (item.get("description") or "").strip()
        if fdc_id and name:
            override = overrides.get(fdc_id, {})
            foods[fdc_id] = {
                "name": name[:250],
                "name_es": override.get("name_es"),
                "category_es": override.get("category_es"),
                "portions_es": override.get("portions_es") or [],
                "category": override.get("category")
                or categories.get(str(item.get("food_category_id") or "")),
                "preparation": override.get("preparation"),
                "region": override.get("region"),
                "aliases": override.get("aliases") or None,
                "nutrients": {},
            }

    for item in load_optional(folder / "food_nutrient.csv"):
        fdc_id = str(item.get("fdc_id") or "")
        key = nutrient_names.get(str(item.get("nutrient_id") or ""))
        if fdc_id in foods and key:
            amount = number(item.get("amount"))
            if amount is not None and amount >= 0:
                foods[fdc_id]["nutrients"].setdefault(key, amount)

    if not foods:
        parser.error(
            f"No foods of data_type={expected_type!r} were found in {folder}. "
            "Check the selected dataset and CSV release."
        )

    now = datetime.now(timezone.utc)
    inserted = updated = 0
    incomplete_macros = 0
    missing_energy = 0
    energy_methods = Counter()

    with SessionLocal() as db:
        for processed, (fdc_id, record) in enumerate(foods.items(), start=1):
            nutrients = record["nutrients"]
            energy_key = next(
                (
                    key
                    for key in (
                        "calories_specific",
                        "calories_legacy",
                        "calories_general",
                    )
                    if key in nutrients
                ),
                None,
            )
            if energy_key is not None:
                nutrients["calories"] = nutrients[energy_key]

            energy_method = {
                "calories_legacy": "legacy",
                "calories_specific": "atwater_specific",
                "calories_general": "atwater_general",
            }.get(energy_key)

            if any(nutrients.get(key) is None for key in CORE_MACROS):
                incomplete_macros += 1
            if nutrients.get("calories") is None:
                missing_energy += 1
            energy_methods[energy_method or "missing"] += 1

            values = {
                "name": record["name"],
                "name_es": record["name_es"],
                "category_es": record["category_es"],
                "owner_id": None,
                "source": "SYSTEM",
                "calories": nutrients.get("calories"),
                "protein_g": nutrients.get("protein_g"),
                "carbs_g": nutrients.get("carbs_g"),
                "fat_g": nutrients.get("fat_g"),
                "serving_grams": portions.get(fdc_id, [{}])[0].get("grams"),
                "reference": "USDA FoodData Central",
                "category": record["category"],
                "preparation": record["preparation"],
                "region": record["region"],
                "data_quality": quality,
                "nutrient_basis": "per_100g",
                "energy_method": energy_method,
                "source_dataset": source_dataset,
                "source_food_id": fdc_id,
                "source_url": f"https://fdc.nal.usda.gov/food-details/{fdc_id}/nutrients",
                "source_version": args.version,
                "imported_at": now,
                "aliases": record["aliases"],
                **{key: nutrients.get(key) for key in OPTIONAL_NUTRIENTS},
            }

            food = db.scalar(
                select(Food).where(
                    Food.source_dataset == source_dataset,
                    Food.source_food_id == fdc_id,
                )
            )
            if food is None:
                inserted += 1
                if not args.dry_run:
                    food = Food(**values)
                    db.add(food)
                    db.flush()
            else:
                updated += 1
                if not args.dry_run:
                    # An import without reviewed overrides must not erase existing
                    # Spanish localization. Empty override fields mean "no update".
                    localized_fields = {"name_es", "category_es"}
                    for key, value in values.items():
                        if key in localized_fields and value is None:
                            continue
                        setattr(food, key, value)

            if not args.dry_run and food is not None:
                for index, pdata in enumerate(portions.get(fdc_id, [])):
                    portion = None
                    if pdata["source_portion_id"]:
                        portion = db.scalar(select(FoodPortion).where(
                            FoodPortion.food_id == food.id,
                            FoodPortion.source_portion_id == pdata["source_portion_id"],
                        ))
                    if portion is None:
                        portion = FoodPortion(food_id=food.id, source_portion_id=pdata["source_portion_id"],
                            name=pdata["name"], grams=pdata["grams"])
                        db.add(portion)
                    else:
                        portion.name, portion.grams = pdata["name"], pdata["grams"]
                    portion.is_default = index == 0
                    translations = record.get("portions_es") or []
                    translated_name = translations[index].strip() if index < len(translations) else ""
                    # Missing translations are not deletion instructions. Preserve
                    # an existing reviewed translation across USDA-only refreshes.
                    if translated_name:
                        portion.name_es = translated_name[:150]

                # Keep USDA-managed portions synchronized when the source file is present.
                # User-created portions (source_portion_id=NULL) are never removed.
                if has_portion_source:
                    current_source_ids = [
                        item["source_portion_id"]
                        for item in portions.get(fdc_id, [])
                        if item["source_portion_id"]
                    ]
                    stale_portions = delete(FoodPortion).where(
                        FoodPortion.food_id == food.id,
                        FoodPortion.source_portion_id.is_not(None),
                    )
                    if current_source_ids:
                        stale_portions = stale_portions.where(
                            ~FoodPortion.source_portion_id.in_(current_source_ids)
                        )
                    db.execute(stale_portions)

            if not args.dry_run and processed % args.batch_size == 0:
                db.commit()

        if not args.dry_run:
            db.commit()

    mode = "DRY RUN — no database changes made" if args.dry_run else "USDA import complete"
    print(f"{mode}:")
    print(f"  Foods scanned: {len(foods)}")
    print(f"  Would insert / inserted: {inserted}")
    print(f"  Would update / updated: {updated}")
    print(f"  Foods with one or more missing core macros: {incomplete_macros}")
    print(f"  Foods without an energy value: {missing_energy}")
    print("  Energy method selection:")
    for method, count in sorted(energy_methods.items()):
        print(f"    {method}: {count}")
    print(f"  Dataset: {source_dataset}")
    print(f"  Release: {args.version}")


if __name__ == "__main__":
    main()
