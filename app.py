import os
import json
import re
import time
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="Product Catalogue Description Writer",
    page_icon="🛍️",
    layout="wide"
)

REQUIRED_COLUMNS = [
    "product_id", "category", "brand", "material",
    "color", "size", "price", "features"
]

KEY_COLUMNS = [
    "category", "brand", "material", "color",
    "size", "price", "features"
]

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY", "")


def count_words(value):
    return len(str(value).strip().split())


def clean_json(text):
    text = text.strip()
    text = re.sub(r"^(?:json)?\s*", "", text)
    text = re.sub(r"\s*$", "", text)
    return json.loads(text)


def validate_generated(data, row):
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    keywords = data.get("keywords", [])

    if not title or len(title) > 70:
        raise ValueError("Title must be between 1 and 70 characters.")

    words = count_words(description)

    if not description or not 60 <= words <= 90:
        raise ValueError(
            f"Description must contain 60–90 words. Received: {words}"
        )

    if not isinstance(keywords, list) or len(keywords) != 5:
        raise ValueError("Exactly five keywords are required.")

    if any(not str(k).strip() for k in keywords):
        raise ValueError("Empty keyword found.")

    source_text = " ".join(
        str(row.get(c, "")) for c in REQUIRED_COLUMNS
    ).lower()

    generated_text = (
        title + " " + description + " " + " ".join(map(str, keywords))
    ).lower()

    numbers = re.findall(r"\b\d+(?:\.\d+)?\b", generated_text)
    source_numbers = set(
        re.findall(r"\b\d+(?:\.\d+)?\b", source_text)
    )

    for number in numbers:
        if number not in source_numbers:
            raise ValueError(
                f"Unsupported number found: {number}"
            )

    return title, description, [
        str(k).strip() for k in keywords
    ]


def generate_content(client, row, tone):
    product = {
        key: str(row.get(key, ""))
        for key in REQUIRED_COLUMNS
    }

    prompt = f"""
You are an accurate e-commerce catalogue copywriter.

Use ONLY the product attributes supplied below.
Never invent product features, benefits, certifications,
origin, warranty, quality claims or specifications.

If an attribute is blank, do not mention it.
Do not add numeric details unless they appear in the input.

Writing tone: {tone}

Product attributes:
{json.dumps(product, ensure_ascii=False)}

Return ONLY valid JSON in this exact structure:

{{
  "title": "Product title with maximum 70 characters",
  "description": "Factual description containing 60 to 90 words",
  "keywords": [
    "keyword 1",
    "keyword 2",
    "keyword 3",
    "keyword 4",
    "keyword 5"
  ]
}}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "Return valid JSON only. "
                    "Never invent product attributes."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        response_format={"type": "json_object"},
    )

    return clean_json(
        response.choices[0].message.content
    )


def make_result(record, status):
    return {
        **record,
        "generated_title": "",
        "generated_description": "",
        "search_keywords": "",
        "title_char_count": 0,
        "description_word_count": 0,
        "status": status
    }


st.title("🛍️ Product Catalogue Description Writer")

st.caption(
    "Generate product titles, descriptions and search keywords "
    "from CSV product attributes."
)

with st.sidebar:
    st.header("Settings")

    tone = st.selectbox(
        "Choose writing tone",
        ["Premium", "Friendly"]
    )

    st.write("*AI Model:*", MODEL_NAME)

    st.info(
        "Your Groq API key is securely read from "
        ".env or Streamlit Secrets. Never share it."
    )


uploaded_file = st.file_uploader(
    "Upload products.csv",
    type=["csv"]
)

if uploaded_file is None:

    sample_path = (
        Path(_file_).parent / "data" / "products.csv"
    )

    st.info(
        "Upload your own CSV, or use the sample dataset below."
    )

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
        st.error(f"Could not read CSV: {exc}")
        st.stop()


if df.empty:
    st.error("The uploaded CSV is empty.")
    st.stop()


missing_columns = [
    col for col in REQUIRED_COLUMNS
    if col not in df.columns
]

if missing_columns:
    st.error(
        "CSV is missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()


st.subheader("1. Uploaded product data")

st.write(
    f"*Rows:* {len(df)} | *Columns:* {len(df.columns)}"
)

if len(df) < 60:
    st.warning(
        "The assignment dataset requires at least 60 rows."
    )

st.dataframe(df, use_container_width=True)


st.subheader("2. Missing attribute check")

missing_report = (
    df[KEY_COLUMNS].isna()
    | df[KEY_COLUMNS].astype(str).apply(
        lambda col: col.str.strip().eq("")
    )
)

missing_counts = (
    missing_report.sum().rename("Missing values")
)

st.dataframe(missing_counts.to_frame())

rows_with_missing = missing_report.any(axis=1).sum()

if rows_with_missing:
    st.warning(
        f"{rows_with_missing} product row(s) have missing attributes."
    )
else:
    st.success("No missing key attributes found.")


st.subheader("3. Generate catalogue content")

api_key = get_api_key()

if not api_key:
    st.error(
        "Groq API key not found. Add GROQ_API_KEY "
        "to Streamlit Secrets."
    )
    st.stop()


# Create or reset results when the input dataset changes.
dataset_signature = str(
    pd.util.hash_pandas_object(df, index=True).sum()
)

if st.session_state.get("dataset_signature") != dataset_signature:
    st.session_state["dataset_signature"] = dataset_signature
    st.session_state["generated_results"] = [None] * len(df)


if st.button(
    "Generate / Resume descriptions for all products",
    type="primary"
):

    client = Groq(api_key=api_key)

    results = st.session_state["generated_results"]

    progress = st.progress(0)
    status = st.empty()

    rate_limit_reached = False

    for index, row in df.iterrows():

        # Skip products already generated successfully.
        existing = results[index]

        if existing is not None:
            if existing["status"] in [
                "Success",
                "Skipped: missing attributes"
            ]:
                progress.progress((index + 1) / len(df))
                continue

        status.write(
            f"Generating product {index + 1} of {len(df)}..."
        )

        record = row.to_dict()

        # Skip rows with missing attributes.
        if any(
            pd.isna(record.get(c))
            or str(record.get(c)).strip() == ""
            for c in KEY_COLUMNS
        ):

            results[index] = make_result(
                record,
                "Skipped: missing attributes"
            )

        else:

            try:
                generated = generate_content(
                    client,
                    row,
                    tone
                )

                title, description, keywords = validate_generated(
                    generated,
                    row
                )

                results[index] = {
                    **record,
                    "generated_title": title,
                    "generated_description": description,
                    "search_keywords": "; ".join(keywords),
                    "title_char_count": len(title),
                    "description_word_count": count_words(description),
                    "status": "Success"
                }

                # Small pause between API requests.
                time.sleep(1)

            except Exception as exc:

                error_message = str(exc)

                if (
                    getattr(exc, "status_code", None) == 429
                    or "rate limit" in error_message.lower()
                ):

                    results[index] = make_result(
                        record,
                        f"Rate limit: {error_message}"
                    )

                    rate_limit_reached = True

                    # Stop safely and preserve completed results.
                    break

                else:

                    results[index] = make_result(
                        record,
                        f"Failed: {error_message}"
                    )

        # Save progress after every product.
        st.session_state["generated_results"] = results

        st.session_state["generated_df"] = pd.DataFrame(
            [r for r in results if r is not None]
        )

        st.session_state["tone_used"] = tone

        progress.progress((index + 1) / len(df))


    st.session_state["generated_results"] = results

    st.session_state["generated_df"] = pd.DataFrame(
        [r for r in results if r is not None]
    )

    if rate_limit_reached:
        status.warning(
            "Groq rate limit reached. Completed products are saved. "
            "Wait until your quota resets, then click Generate / Resume."
        )
    else:
        status.success(
            "Generation process completed. Review your results below."
        )


# Display results
if "generated_df" in st.session_state:

    out = st.session_state["generated_df"]

    st.subheader("4. Before-and-after results")

    if not out.empty:

        display_cols = [
            "product_id",
            "brand",
            "category",
            "generated_title",
            "generated_description",
            "search_keywords",
            "title_char_count",
            "description_word_count",
            "status"
        ]

        st.dataframe(
            out[display_cols],
            use_container_width=True
        )

        success_count = (
            out["status"] == "Success"
        ).sum()

        skipped_count = (
            out["status"] == "Skipped: missing attributes"
        ).sum()

        failed_count = len(out) - success_count - skipped_count

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Products processed",
            len(out)
        )

        c2.metric(
            "Successful",
            int(success_count)
        )

        c3.metric(
            "Skipped / failed",
            int(failed_count)
        )

        csv_bytes = out.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇️ Download generated catalogue CSV",
            data=csv_bytes,
            file_name="generated_product_catalogue.csv",
            mime="text/csv"
        )

        if failed_count > 0:
            st.info(
                "Some products are incomplete. Click "
                "'Generate / Resume' again after resolving "
                "the API limit or other errors."
            )

st.divider()
