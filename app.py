"""
Interface visual para o Lead Normalizer.
Rode com: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import io
from cleaner import load_file, clean_dataframe

st.set_page_config(
    page_title="Lead CSV Cleaner",
    page_icon="🧹",
    layout="centered"
)

st.title("🧹 Lead & CSV Cleaner")
st.caption("Upload your messy CSV or Excel — get a clean, deduplicated file back in seconds.")

uploaded = st.file_uploader(
    "Drop your file here",
    type=["csv", "xlsx", "xls"],
    help="Supports CSV and Excel files"
)

if uploaded:
    # Lê o arquivo
    ext = uploaded.name.split(".")[-1].lower()
    if ext in ["xlsx", "xls"]:
        df_raw = pd.read_excel(uploaded)
    else:
        df_raw = pd.read_csv(uploaded, on_bad_lines="skip")

    st.subheader("📋 Preview — Raw data")
    st.dataframe(df_raw.head(10), use_container_width=True)
    st.caption(f"{len(df_raw)} rows detected")

    if st.button("✨ Clean it!", type="primary", use_container_width=True):
        with st.spinner("Cleaning..."):
            df_clean, stats = clean_dataframe(df_raw.copy())

        # Métricas lado a lado
        st.subheader("📊 Results")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Original rows", stats["original_rows"])
        col2.metric("Exact dupes removed", stats.get("exact_duplicates_removed", 0))
        col3.metric("Fuzzy dupes removed", stats.get("fuzzy_duplicates_removed", 0))
        col4.metric("Clean rows", stats["final_rows"], delta=f"-{stats['original_rows'] - stats['final_rows']}")

        if stats.get("invalid_emails", 0) > 0:
            st.warning(f"⚠️ {stats['invalid_emails']} invalid emails flagged as INVALID in the email column.")

        st.subheader("✅ Preview — Clean data")
        st.dataframe(df_clean.head(10), use_container_width=True)

        # Botão de download
        csv_bytes = df_clean.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download clean CSV",
            data=csv_bytes,
            file_name="leads_clean.csv",
            mime="text/csv",
            use_container_width=True,
            type="primary"
        )

st.divider()
st.caption("Built with Python + pandas · github.com/Yllodido3d/lead-csv-cleaner")
