# KenFit Nutrition Data Catalog

## Goal

Build a traceable, extensible food catalog with international coverage and priority for Panama and Latin America. Quantity is not a substitute for quality: an estimate must never be displayed as an analytical or label-derived value.

## Current-state audit (base: feature/kenfit-cycle)

- The original Food model held four mandatory macro values, an optional serving weight, and a free-text reference.
- The four macro values were implicitly expressed per 100 g.
- The platform seed contained six illustrative foods with approximate demo values.
- The mobile picker downloaded every page and filtered the full list on-device.
- Meal entries snapshot calories and the four macros, preserving historical logs if a catalog value later changes.

## Official data sources and their limits

1. **USDA FoodData Central (FDC)** is the first international catalog source. USDA publishes separate downloadable CSV/JSON releases for Foundation Foods, SR Legacy, FNDDS, and Branded Foods. USDA describes Foundation Foods as analytically derived, FNDDS as compiled from FDC data types for reported foods, Branded Foods as manufacturer label information, and SR Legacy as a historical dataset whose values can derive from analysis, calculation, or literature.
2. USDA states that FoodData Central data are public domain/CC0 1.0. Preserve the FDC ID, dataset, release, official record URL, and USDA attribution.
3. **FAO/INFOODS** is the discovery directory for regional composition tables, including Latin American and Central American material such as INCAP. A directory entry does not itself grant permission to republish a table; check the license/reuse terms of each actual table before importing.
4. Add Panama/Central American records only from source material with documented provenance and reuse terms. Never infer values or copy a table merely because it is listed in INFOODS.
5. Branded records must remain label-derived and distinct from analytically measured generic foods.

## Implemented data model

- Keep source for ownership/visibility (SYSTEM or USER); provenance is stored separately.
- source_dataset + source_food_id identify an external record and are protected by a unique index, making imports repeatable.
- Provenance includes source URL, dataset release, import timestamp, data-quality class, nutrient basis, and the calorie-energy method used where the source exposes it.
- Nutrient basis is explicit (per_100g). Values are normalized to 100 g of edible food where the source defines that basis.
- Data quality values: analytical, reference, calculated, label, estimated, and user_provided.
- Optional nutrients: fiber, total sugars, saturated fat, sodium, cholesterol, potassium, calcium, and iron. A missing value stays null; it is not converted to zero.
- Category, preparation, region, and localized aliases are supported.
- Food and meal snapshot names support 250 characters.
- Meal entries snapshot calories, macros, and available optional nutrients. Daily totals preserve unknown values as null if any logged food lacks that nutrient; missing data are never treated as zero.

## Import workflow

The offline importer is backend/app/import_usda_fdc.py. It supports:
- Foundation Foods (--dataset foundation, quality analytical)
- SR Legacy (--dataset sr_legacy, quality reference)
- FNDDS (--dataset fndds, quality calculated)

For the current Foundation Foods release, use the October 2026 v2 CSV archive (the USDA download page notes that the earlier CSV had a correction on November 19, 2026). Example, run from backend/ after extracting the archive:

    python -m app.import_usda_fdc /path/to/extracted/csv --dataset foundation --version 2026-10-v2

Optional reviewed Spanish aliases and regional metadata can be provided in a CSV with columns fdc_id,aliases,category,preparation,region. Separate aliases with semicolons. Do not guess translations or preparation states; only add reviewed mappings. A blank template is stored at backend/data/nutrition/food_overrides.template.csv.

The importer:
- reads the extracted CSVs offline (no runtime USDA API key or dependency);
- requires calories, protein, carbohydrate, and fat to be present, and skips records missing any core value rather than substituting zero;
- for Foundation Foods, prefers Atwater specific energy (nutrient 2048), then Atwater general energy (2047); for legacy records it uses Energy (1008). The selected method is stored on the food record;
- stores other nutrients as nullable values;
- uses the source food ID rather than name matching;
- updates only records owned by that USDA dataset and is idempotent by source ID;
- records the release and import timestamp;
- keeps downloaded archives and working data outside Git.

Start with Foundation Foods and SR Legacy. FNDDS can be added selectively after assessing the import size and duplicate food descriptions. Branded Foods is intentionally excluded from the first beta import because of its scale and label-derived nature. Do not import the multi-gigabyte full dump blindly into the beta database.

## API and mobile

- Existing /nutrition/foods and meal endpoints remain compatible.
- /nutrition/foods now supports server-side search, pagination, and filters for category, preparation, data quality, and region.
- Search checks food names and reviewed aliases. The mobile picker queries the backend as the user types rather than downloading the entire catalog.
- The food picker displays quality/source badges and flags estimated and user-provided values.
- Custom foods remain available and are classified as user_provided.
- Optional nutrients are displayed only when the source supplies a value and are accumulated into meal/day snapshots without silently substituting zero.

## Regional localization plan

USDA records are the international starting layer, not proof that an item is a Panamanian variety or preparation. Regional coverage will be added as a separate curated layer after source licenses are checked. Local Spanish aliases and common names should be reviewed against the exact source food ID; do not auto-translate names or merge foods that differ by variety, preparation, edible portion, or cooking method.

## Rollout safety

- Work on feature/nutrition-food-database, based on feature/kenfit-cycle.
- The Alembic migration is additive; it does not rewrite earlier migrations or delete foods/meals.
- Validate migration upgrade/downgrade, SQLite and PostgreSQL tests, importer behavior, and Android flows before launch.
- No migration has been applied to Neon; Render has not been changed and no new APK has been published.
