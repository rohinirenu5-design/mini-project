import os
import json
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(page_title="Product Catalogue Description Writer", page_icon="🛍️", layout="wide")

REQUIRED_COLUMNS = [
    "product_id", "category", "brand", "material",
    "color", "size", "price", "features"
]
KEY_COLUMNS = ["category", "brand", "material", "color", "size", "price", "features"]
MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY", "")

def count_words(value):
    return len(str(value).strip().split())

def clean_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)

def validate_generated(data, row):
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    keywords = data.get("keywords", [])

    if not title or len(title) > 70:
        raise ValueError("Generated title is empty or longer than 70 characters.")
    words = count_words(description)
    if not description or not 60 <= words <= 90:
        raise ValueError(f"Description must contain 60–90 words (received {words}).")
    if not isinstance(keywords, list) or len(keywords) != 5:
        raise ValueError("AI must return exactly five search keywords.")
    if any(not str(k).strip() for k in keywords):
        raise ValueError("One or more search keywords are empty.")

    # Basic guard against unsupported numeric prices/specifications.
    source_text = " ".join(str(row.get(c, "")) for c in REQUIRED_COLUMNS).lower()
    generated_text = (title + " " + description + " " + " ".join(map(str, keywords))).lower()
    numbers = re.findall(r"\b\d+(?:\.\d+)?\b", generated_text)
    source_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", source_text))
    for number in numbers:
        if number not in source_numbers:
            raise ValueError(f"Generated content contains a number not present in the product row: {number}")
    return title, description, [str(k).strip() for k in keywords]

def generate_content(client, row, tone):
    product = {key: str(row.get(key, "")) for key in REQUIRED_COLUMNS}
    prompt = f"""
You are an accurate e-commerce catalogue copywriter.
Use ONLY the product attributes in the JSON below. Do not invent or assume
features, benefits, certifications, origin, warranty, quality claims, or specifications.
If an attribute is blank, do not mention it. Do not add any numeric detail unless
it appears in the supplied attributes.

Writing tone: {tone}
Product attributes:
{json.dumps(product, ensure_ascii=False)}

Return ONLY valid JSON in this exact structure:
{{
  "title": "A product title of at most 70 characters",
  "description": "A factual description containing 60 to 90 words",
  "keywords": ["keyword 1", "keyword 2", "keyword 3", "keyword 4", "keyword 5"]
}}
"""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "Return valid JSON only. Never invent product attributes."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        response_format={"type": "json_object"},
    )
    return clean_json(response.choices[0].message.content)

st.title("🛍️ Product Catalogue Description Writer")
st.caption("Generate product titles, descriptions and search keywords from CSV product attributes.")

with st.sidebar:
    st.header("Settings")
    tone = st.selectbox("Choose writing tone", ["Premium", "Friendly"])
    st.write("**AI model:**", MODEL_NAME)
    st.info("Your Groq API key is read from .env or Streamlit Secrets. Never share it.")

uploaded_file = st.file_uploader("Upload products.csv", type=["csv"])
if uploaded_file is None:
    sample_path = Path(__file__).parent / "data" / "products.csv"
    st.info("Upload your own CSV, or use the sample dataset below.")
    if sample_path.exists():
        if st.button("Load sample dataset"):
            st.session_state["sample_mode"] = True
    if not st.session_state.get("sample_mode", False):
        st.stop()
    df = pd.read_csv(sample_path)
else:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        st.error(f"Could not read this CSV file: {exc}")
        st.stop()

if df.empty:
    st.error("The uploaded CSV is empty.")
    st.stop()

missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
if missing_columns:
    st.error("CSV is missing required columns: " + ", ".join(missing_columns))
    st.stop()

st.subheader("1. Uploaded product data")
st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
if len(df) < 60:
    st.warning("The assignment dataset requires at least 60 rows. Add more products before final submission.")
st.dataframe(df, use_container_width=True)

st.subheader("2. Missing attribute check")
missing_report = df[KEY_COLUMNS].isna() | df[KEY_COLUMNS].astype(str).apply(lambda col: col.str.strip().eq(""))
missing_counts = missing_report.sum().rename("Missing values")
st.dataframe(missing_counts.to_frame(), use_container_width=True)
rows_with_missing = missing_report.any(axis=1).sum()
if rows_with_missing:
    st.warning(f"{rows_with_missing} product row(s) have missing key attributes. Review them before generation.")
else:
    st.success("No missing key attributes found.")

st.subheader("3. Generate catalogue content")
api_key = get_api_key()
if not api_key:
    st.error("Groq API key not found. Add GROQ_API_KEY to your .env file or Streamlit Secrets.")
    st.stop()

if st.button("Generate descriptions for all products", type="primary"):
    client = Groq(api_key=api_key)
    results = []
    progress = st.progress(0)
    status = st.empty()
    for index, row in df.iterrows():
        status.write(f"Generating product {index + 1} of {len(df)}...")
        record = row.to_dict()
        if any(pd.isna(record.get(c)) or str(record.get(c)).strip() == "" for c in KEY_COLUMNS):
            results.append({**record, "generated_title": "", "generated_description": "",
                            "search_keywords": "", "title_char_count": 0,
                            "description_word_count": 0, "status": "Skipped: missing attributes"})
        else:
            try:
                generated = generate_content(client, row, tone)
                title, description, keywords = validate_generated(generated, row)
                results.append({**record, "generated_title": title,
                                "generated_description": description,
                                "search_keywords": "; ".join(keywords),
                                "title_char_count": len(title),
                                "description_word_count": count_words(description),
                                "status": "Success"})
            except Exception as exc:
                results.append({**record, "generated_title": "", "generated_description": "",
                                "search_keywords": "", "title_char_count": 0,
                                "description_word_count": 0, "status": f"Failed: {exc}"})
        progress.progress((index + 1) / len(df))
    st.session_state["generated_df"] = pd.DataFrame(results)
    st.session_state["tone_used"] = tone
    status.success("Generation process completed. Review the results below.")

if "generated_df" in st.session_state:
    out = st.session_state["generated_df"]
    st.subheader("4. Before-and-after results")
    display_cols = ["product_id", "brand", "category", "generated_title",
                    "generated_description", "search_keywords",
                    "title_char_count", "description_word_count", "status"]
    st.dataframe(out[display_cols], use_container_width=True)
    success_count = (out["status"] == "Success").sum()
    failed_count = len(out) - success_count
    c1, c2, c3 = st.columns(3)
    c1.metric("Products processed", len(out))
    c2.metric("Successful", int(success_count))
    c3.metric("Skipped / failed", int(failed_count))
    csv_bytes = out.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Download generated catalogue CSV",
        data=csv_bytes,
        file_name="generated_product_catalogue.csv",
        mime="text/csv",
    )

st.divider()
st.caption("Review AI-generated content before publishing. The application validates output length and basic numeric consistency; human review is still required.")
