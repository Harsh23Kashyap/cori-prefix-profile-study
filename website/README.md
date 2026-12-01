# Site for study-021: Cori with a 10% reuse profile

A static page with one case bench. `build/project_data.py` writes `public/data.json` from validated results only and stops if a validation failed, an input hash changed, or a shown value is missing from claim C16. `build/check_projection.py` compares every projected field back to `claims.json` and `results/`.

Build and check, from this folder:

```
npm install
npm run build
npm run check
python3 tools/check_export.py <exported file>
```

QA, from the toolkit: `cd ../../toolkit/qa && node qa.mjs <package folder>`. Design decisions are in `UI-SPEC.md`, the visual review in `UNSLOP_REVIEW.md`.

`vite.config.ts` reads the serving path from `SITE_BASE` (default `./`).
