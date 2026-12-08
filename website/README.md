# website

Static site for this study (Vite and TypeScript). `build/project_data.py` projects values from results/ and claims.json into data.json; `build/check_projection.py` checks every value against its source and against the claim display values; `tools/check_export.py <file>` checks a seed export from the inspector.

    npm ci
    npm run build      # writes dist/
    npm run check
    npm run preview    # 127.0.0.1 only

Set SITE_BASE to the path the host serves the site under before building (default ./).
