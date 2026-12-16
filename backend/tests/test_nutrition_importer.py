import csv
import sys

from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.import_usda_fdc import main
from app.models.nutrition import Food, FoodPortion


def write_csv(folder, name, fields, rows):
    with (folder / name).open("w", encoding="latin-1", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_usda_import_is_idempotent_and_preserves_provenance(tmp_path, monkeypatch):
    write_csv(
        tmp_path,
        "nutrient.csv",
        ["id", "name", "unit_name"],
        [
            {"id": "2047", "name": "Energy (Atwater General Factors)", "unit_name": "KCAL"},
            {"id": "2048", "name": "Energy (Atwater Specific Factors)", "unit_name": "KCAL"},
            {"id": "1008", "name": "Energy", "unit_name": "KCAL"},
            {"id": "1003", "name": "Protein", "unit_name": "G"},
            {"id": "1005", "name": "Carbohydrate, by difference", "unit_name": "G"},
            {"id": "1004", "name": "Total lipid (fat)", "unit_name": "G"},
            {"id": "1079", "name": "Fiber, total dietary", "unit_name": "G"},
        ],
    )
    write_csv(
        tmp_path,
        "food_category.csv",
        ["id", "description"],
        [{"id": "1", "description": "Fruits"}],
    )
    write_csv(
        tmp_path,
        "food.csv",
        ["fdc_id", "data_type", "description", "food_category_id"],
        [
            {
                "fdc_id": "12345",
                "data_type": "foundation_food",
                "description": "Test banana",
                "food_category_id": "1",
            }
        ],
    )
    write_csv(
        tmp_path,
        "food_portion.csv",
        ["id", "fdc_id", "gram_weight", "portion_description", "seq_num"],
        [
            {"id": "501", "fdc_id": "12345", "gram_weight": "118", "portion_description": "one medium", "seq_num": "1"},
            {"id": "502", "fdc_id": "12345", "gram_weight": "150", "portion_description": "one large", "seq_num": "2"},
        ],
    )
    write_csv(
        tmp_path,
        "food_nutrient.csv",
        ["fdc_id", "nutrient_id", "amount"],
        [
            {"fdc_id": "12345", "nutrient_id": "2047", "amount": "90"},
            {"fdc_id": "12345", "nutrient_id": "2048", "amount": "88"},
            {"fdc_id": "12345", "nutrient_id": "1008", "amount": "89"},
            {"fdc_id": "12345", "nutrient_id": "1003", "amount": "1.09"},
            {"fdc_id": "12345", "nutrient_id": "1005", "amount": "22.84"},
            {"fdc_id": "12345", "nutrient_id": "1004", "amount": "0.33"},
            {"fdc_id": "12345", "nutrient_id": "1079", "amount": "2.6"},
        ],
    )
    overrides_path = tmp_path / "overrides.csv"
    write_csv(
        tmp_path,
        "overrides.csv",
        ["fdc_id", "name_es", "category_es", "portions_es"],
        [{"fdc_id": "12345", "name_es": "Plátano de prueba", "category_es": "Frutas", "portions_es": "mediana||grande"}],
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "import_usda_fdc", str(tmp_path), "--dataset", "foundation",
            "--version", "2026-10", "--overrides", str(overrides_path),
        ],
    )

    main()
    main()

    with SessionLocal() as db:
        food = db.scalar(
            select(Food).where(
                Food.source_dataset == "USDA_FDC_FOUNDATION",
                Food.source_food_id == "12345",
            )
        )
        assert food is not None
        assert food.data_quality == "analytical"
        assert food.calories == 88
        assert food.energy_method == "atwater_specific"
        assert food.fiber_g == 2.6
        assert food.serving_grams == 118
        portions = list(db.scalars(select(FoodPortion).where(FoodPortion.food_id == food.id).order_by(FoodPortion.grams)))
        assert len(portions) == 2
        assert portions[0].grams == 118 and portions[0].is_default is True
        assert portions[0].name_es == "mediana"
        assert portions[1].grams == 150
        assert portions[1].name_es is None

    # A later USDA release removes portion 502 and adds 503. The import must
    # retain the unchanged portion, add the new one, and remove the stale one.
    write_csv(
        tmp_path,
        "food_portion.csv",
        ["id", "fdc_id", "gram_weight", "portion_description", "seq_num"],
        [
            {"id": "501", "fdc_id": "12345", "gram_weight": "118", "portion_description": "one medium", "seq_num": "1"},
            {"id": "503", "fdc_id": "12345", "gram_weight": "200", "portion_description": "one extra large", "seq_num": "3"},
        ],
    )
    write_csv(
        tmp_path,
        "overrides.csv",
        ["fdc_id", "name_es", "category_es", "portions_es"],
        [{"fdc_id": "12345", "name_es": "Plátano de prueba", "category_es": "Frutas", "portions_es": "mediana|grande"}],
    )
    main()

    with SessionLocal() as db:
        food = db.scalar(
            select(Food).where(
                Food.source_dataset == "USDA_FDC_FOUNDATION",
                Food.source_food_id == "12345",
            )
        )
        portions = list(db.scalars(
            select(FoodPortion).where(FoodPortion.food_id == food.id).order_by(FoodPortion.grams)
        ))
        assert len(portions) == 2
        assert {portion.source_portion_id for portion in portions} == {"501", "503"}
        assert portions[0].name_es == "mediana"
        assert portions[1].name_es == "grande"
        assert food.source_version == "2026-10"
        assert (
            db.scalar(
                select(func.count())
                .select_from(Food)
                .where(
                    Food.source_dataset == "USDA_FDC_FOUNDATION",
                    Food.source_food_id == "12345",
                )
            )
            == 1
        )

    # A USDA-only refresh without an overrides file must preserve reviewed
    # Spanish names for both foods and portions.
    monkeypatch.setattr(
        sys,
        "argv",
        ["import_usda_fdc", str(tmp_path), "--dataset", "foundation", "--version", "2026-11"],
    )
    main()

    with SessionLocal() as db:
        food = db.scalar(
            select(Food).where(
                Food.source_dataset == "USDA_FDC_FOUNDATION",
                Food.source_food_id == "12345",
            )
        )
        assert food.name_es == "Plátano de prueba"
        assert food.category_es == "Frutas"
        portions = list(db.scalars(
            select(FoodPortion).where(FoodPortion.food_id == food.id).order_by(FoodPortion.grams)
        ))
        assert {portion.source_portion_id: portion.name_es for portion in portions} == {
            "501": "mediana",
            "503": "grande",
        }
