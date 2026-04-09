# 🧹 Lead & CSV Cleaner

Cleans, standardizes and deduplicates CSV/Excel lead files in seconds.

## Features
- Auto-detects column names (name, email, phone, company) in English/Portuguese
- Validates and flags invalid emails
- Formats phone numbers
- Removes exact duplicates
- Removes fuzzy duplicates (e.g. "Acme Corp" vs "Acme Corporation")

## Install
```bash
pip install pandas openpyxl fuzzywuzzy python-Levenshtein streamlit
```

## Usage

### CLI (command line)
```bash
python cleaner.py input.csv output_clean.csv
```

### Visual UI
```bash
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

## Column name auto-mapping
The script recognizes these column names automatically:

| Your column | Standardized to |
|---|---|
| nome, full name, contact | name |
| e-mail, mail, correo | email |
| telefone, tel, celular, mobile | phone |
| empresa, organization | company |
