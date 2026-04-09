"""
Lead & CSV Normalizer
Limpa, padroniza e remove duplicatas de arquivos CSV/Excel.
Uso: python cleaner.py input.csv output.csv
"""

import pandas as pd
import re
import sys
import os
from fuzzywuzzy import fuzz

# ─── CONFIGURAÇÃO ────────────────────────────────────────────────────────────

# Mapeamento de nomes alternativos de colunas → nome padrão
COLUMN_MAP = {
    "nome": "name",
    "nome completo": "name",
    "full name": "name",
    "contact": "name",
    "e-mail": "email",
    "e mail": "email",
    "mail": "email",
    "correo": "email",
    "telefone": "phone",
    "tel": "phone",
    "celular": "phone",
    "mobile": "phone",
    "cell": "phone",
    "empresa": "company",
    "company name": "company",
    "organization": "company",
    "negócio": "company",
}

FUZZY_THRESHOLD = 85  # % de similaridade pra considerar duplicata

# ─── FUNÇÕES ─────────────────────────────────────────────────────────────────

def load_file(path: str) -> pd.DataFrame:
    """Carrega CSV ou Excel automaticamente."""
    ext = os.path.splitext(path)[1].lower()
    if ext in [".xlsx", ".xls"]:
        return pd.read_excel(path)
    return pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Padroniza nomes de colunas usando o mapa."""
    df.columns = df.columns.str.strip().str.lower()
    df = df.rename(columns=COLUMN_MAP)
    return df


def clean_email(email) -> str:
    """Valida e limpa e-mails."""
    if pd.isna(email):
        return ""
    email = str(email).strip().lower()
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return email if re.match(pattern, email) else "INVALID"


def clean_phone(phone) -> str:
    """Remove tudo que não é número e padroniza."""
    if pd.isna(phone):
        return ""
    digits = re.sub(r"\D", "", str(phone))
    if len(digits) < 7:
        return "INVALID"
    # Formata como +XX (XX) XXXXX-XXXX se tiver DDD
    if len(digits) == 11:
        return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
    if len(digits) == 10:
        return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"
    return digits


def clean_name(name) -> str:
    """Title case e remove espaços extras."""
    if pd.isna(name):
        return ""
    return " ".join(str(name).strip().title().split())


def remove_fuzzy_duplicates(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """
    Remove duplicatas 'quase iguais' usando fuzzy matching.
    Ex: 'Acme Corp' e 'Acme Corporation' → mantém o primeiro.
    """
    if column not in df.columns:
        return df

    values = df[column].fillna("").tolist()
    to_drop = set()

    for i in range(len(values)):
        if i in to_drop:
            continue
        for j in range(i + 1, len(values)):
            if j in to_drop:
                continue
            score = fuzz.token_sort_ratio(values[i], values[j])
            if score >= FUZZY_THRESHOLD and values[i] != "":
                to_drop.add(j)

    return df.drop(index=list(to_drop)).reset_index(drop=True)


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Pipeline completo de limpeza. Retorna df limpo + relatório."""
    stats = {"original_rows": len(df)}

    df = normalize_columns(df)

    # Aplica limpeza por tipo de coluna
    if "email" in df.columns:
        df["email"] = df["email"].apply(clean_email)
    if "phone" in df.columns:
        df["phone"] = df["phone"].apply(clean_phone)
    if "name" in df.columns:
        df["name"] = df["name"].apply(clean_name)

    # Remove linhas completamente vazias
    df = df.dropna(how="all")

    # Remove duplicatas exatas
    before_dedup = len(df)
    df = df.drop_duplicates()
    stats["exact_duplicates_removed"] = before_dedup - len(df)

    # Remove duplicatas fuzzy (por empresa ou nome)
    fuzzy_col = "company" if "company" in df.columns else "name"
    if fuzzy_col in df.columns:
        before_fuzzy = len(df)
        df = remove_fuzzy_duplicates(df, fuzzy_col)
        stats["fuzzy_duplicates_removed"] = before_fuzzy - len(df)

    stats["invalid_emails"] = (df.get("email", pd.Series([])) == "INVALID").sum() if "email" in df.columns else 0
    stats["final_rows"] = len(df)

    return df, stats


def print_report(stats: dict):
    print("\n" + "="*45)
    print("         RELATÓRIO DE LIMPEZA")
    print("="*45)
    print(f"  Linhas originais:        {stats['original_rows']}")
    print(f"  Duplicatas exatas:       {stats.get('exact_duplicates_removed', 0)}")
    print(f"  Duplicatas fuzzy:        {stats.get('fuzzy_duplicates_removed', 0)}")
    print(f"  E-mails inválidos:       {stats.get('invalid_emails', 0)}")
    print(f"  Linhas no arquivo final: {stats['final_rows']}")
    print("="*45 + "\n")


# ─── EXECUÇÃO ────────────────────────────────────────────────────────────────

def run(input_path: str, output_path: str):
    print(f"\n📂 Carregando: {input_path}")
    df = load_file(input_path)

    print("🧹 Limpando dados...")
    df_clean, stats = clean_dataframe(df)

    df_clean.to_csv(output_path, index=False, encoding="utf-8")
    print(f"✅ Salvo em: {output_path}")
    print_report(stats)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python cleaner.py <input.csv> <output_clean.csv>")
        sys.exit(1)
    run(sys.argv[1], sys.argv[2])
