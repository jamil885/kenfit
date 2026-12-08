# KenFit Nutrition Data Catalog

## Goal

Replace the six-row illustrative food seed with a traceable, extensible nutrition catalog. The catalog must support international foods while prioritizing Panama and Latin America, and must never present estimated values as verified measurements.

## Current-state audit (feature/kenfit-cycle)

- `Food` stores only name, ownership/source, four macronutrient values, an optional serving weight, and a free-text reference.
- The four macro values are implicitly expressed per 100 g; the schema does not state that basis.
- The platform seed contains only six foods and explicitly labels their values as representative demo/approximate values.
- The mobile food picker downloads every page and filters the full list on-device by name.
- Meal calculations scale calories, protein, carbohydrates, and fat linearly by grams; meal entries snapshot those values at logging time.
- No structured category, preparation state, country/region, source dataset identifier, source version, data-quality status, aliases, fiber, sugars, sodium, or other micronutrients exist.
- User-created foods are separate from platform foods and platform foods are read-only.

## Data-source policy

1. **USDA FoodData Central** is the initial international source for analytical/reference foods and branded label records where useful. Its downloadable CSV/JSON datasets and data-type documentation are published by USDA. FDC data are CC0 1.0/public domain; retain USDA attribution and the original FDC identifier.
2. **FAO/INFOODS** is the discovery and provenance directory for regional composition tables. The directory identifies Latin American and Central American tables, including INCAP publications. A directory listing does not itself grant a right to republish every listed table; verify availability and reuse terms for each dataset before importing it.
3. Add Panama/Central American records only from source material whose reuse terms and provenance can be documented. Never copy a table merely because it appears in the INFOODS directory.
4. Product-label records must be clearly identified as label-derived, retain brand and package/source identifiers where available, and must not be confused with analytically measured generic foods.

## Data model principles

- Keep `source` as the existing ownership/visibility discriminator (`SYSTEM` or `USER`). Do not overload it with dataset provenance.
- Add separate provenance fields: dataset/provider, external food ID, source URL/reference, dataset release/version, and retrieval/import date.
- Make nutrient basis explicit and normalize nutrient values to per 100 g of edible portion. Preserve original food description and preparation state (raw, cooked, baked, boiled, drained, etc.).
- Distinguish data quality/type: analytical/reference, label-derived, calculated, or estimated. Legacy demo foods must remain explicitly estimated until replaced by source-backed records.
- Add optional nutrient values rather than treating missing nutrients as zero. At minimum, plan for fiber, total sugars, saturated fat, sodium, cholesterol, potassium, calcium, and iron.
- Support category, locale/country relevance, and searchable localized aliases.
- Preserve meal-entry nutrient snapshots so future catalog corrections do not silently rewrite a user's historical food log.
- Preserve user-owned foods and existing meal history during all migrations and imports.

## Import and deduplication

- Build an offline, repeatable importer for documented USDA FDC CSV releases; do not make the production API depend on USDA availability or require an API key at runtime.
- Identify source rows by `(source_dataset, source_food_id)`; imports must be idempotent and update only rows owned by the importer.
- Normalize names for matching, but never merge foods solely because their names are similar. Preparation, edible state, and source record identity matter.
- Keep source files outside Git and outside the application repository. Store only the curated/imported records and provenance in the database.
- Start with Foundation Foods and FNDDS for generic foods/meal forms. Treat Branded Foods as a separately scoped dataset because it is large and label-derived. Do not import the multi-gigabyte full catalog blindly into the beta database.

## API and mobile direction

- Keep existing `/nutrition/foods` and meal endpoints compatible.
- Add structured search filters (category, preparation, data quality, country/region) and server-side pagination.
- Return provenance and data-quality metadata with each food; show a clear badge such as “USDA”, “Etiqueta”, or “Estimado”.
- Add fiber and selected micronutrients to food details and meal calculations, with nullable values represented as unavailable—not zero.
- Search should happen on the backend. The mobile client should request results as the user types and should not download the entire catalog to filter locally.
- Keep custom food creation available, but ask users to identify the source (e.g. package label) and label these records as user-provided.

## Rollout safety

- Work on a dedicated feature branch based on `feature/kenfit-cycle`.
- Add an additive Alembic migration; do not rewrite prior migrations.
- Test migration upgrade/downgrade and existing nutrition flows on local PostgreSQL/SQLite CI.
- Do not run migrations on Neon, change Render, or publish a new APK until local validation and explicit approval.
