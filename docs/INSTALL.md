# Windows installation and use

1. Close Power BI Desktop and the FIN360 modern launcher. Do not close a running dashboard until you have saved your work.
2. Save the complete ZIP in Downloads. For a first installation, execute this one CMD command:

```
python -m zipfile -e "%USERPROFILE%\Downloads\FIN360_Module5_Final_Complete_Project.zip" "C:\FIN360_AI" && call "C:\FIN360_AI\FIN360_Module5_Final\START_FIN360_M5.bat"
```

If you already have a Module 5 folder, back it up before extracting. Do not extract over a modified workbook. On later runs, simply call `C:\FIN360_AI\FIN360_Module5_Final\START_FIN360_M5.bat` using quotes. If file not found, use `dir "%USERPROFILE%\Downloads\*Module5*"` and substitute actual filename. Do not delete Modules 1–4.

## What is automated
Pipeline checks, automated tests, SQL reports, default workbook cache reconciliation, native Power BI report creation, launcher registration (if modern launcher installed), and source-only GitHub folder preparation. Every existing module registration is retained. A custom Module 5 registration or nonempty portfolio is preserved instead of overwritten. Installer backs up the existing launcher JSON and never changes the executable GUI or other module files. If a report folder already exists it is retained; inspect it before assuming a new definition has been deployed.

## Power BI manual steps
If Power BI opens, select Home → Refresh and accept only the expected local CSV connections. Check all 10 pages and correct display of percentages. File → Save As:
`C:\FIN360_AI\FIN360_Module5_Final\FIN360_Module5_FPA.pbix`
Then File → Export → Export to PDF. Native Power BI rendering was not available in the test environment; PBIP structural tests do not replace DAX/runtime verification. If it does not open, use:
```
start "" "C:\FIN360_AI\FIN360_PowerBI_Module5\FIN360_Module5_FPA.pbip"
```
No need to import files or draw charts manually. Excel, HTML and Python run independently of Power BI.

## Launcher and GitHub
Reopen the existing FIN360 shortcut. Module 5 should show its offline dashboard, Excel, Power BI and guide links. If it remains locked, check `C:\FIN360_AI\FIN360_Launcher\modules.local.json` and compare entry `5` with `ENTRY` in install.py. Never overwrite a custom entry without a backup. Missing modern launcher is a nonfatal skip; `OPEN_DASHBOARD.bat` still works.

Review the source-only portfolio at `C:\FIN360_AI\GitHub_Portfolio\FIN360-AI-Financial-Planning-Analysis`. Create an empty private GitHub repository of that name. Verify licensing, files, email, screenshots and Git history before publication. From local repository directory:
```
git init -b main
git add .
git status --short
git --no-pager diff --cached --stat
git commit -m "Add FIN360 AI financial planning and analysis portfolio"
git remote add origin https://github.com/vijaykumbhar0057-hash/FIN360-AI-Financial-Planning-Analysis.git
git push -u origin main
```
If already initialized, skip init/remote commands. No automatic commit, push, visibility change or profile editing occurs. Export genuine report images first and review licensing. Use docs/PROFILE_SECTION.md as an optional profile addition.

## Changing inputs
Excel Inputs, Products, Initiatives and source data sheets may be edited for teaching. Keep a copy of the original workbook. The workbook is laid out for the default five-year capex and four initiatives; don't change those counts without extending rows/formulas. Editing Python config/data changes CSV/SQLite/HTML, not Excel. Run `python pipeline.py` and `python run_sql.py` to regenerate analytics; refresh Power BI. Default regression tests and saved workbook comparisons intentionally depend on fixed teaching inputs. The default verifier checks caches and stops if Python inputs change. Manually reconcile a changed model in Excel. Do not claim a cached-value check is a native Excel runtime test.
