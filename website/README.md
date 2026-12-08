# Website

Static site for the split-half check of Eq. 3. `npm ci && npm run build` writes `dist/` (data from `build/project_data.py`, which refuses to run unless the validation passed and its inputs are unchanged). `npm run check` compares `dist/data.json` back to `claims.json` and the results file. `python3 tools/check_export.py <file>` checks a downloaded check record.
