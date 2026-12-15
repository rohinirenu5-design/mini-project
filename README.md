# Product Catalogue Description Writer

A Streamlit application that uses the Groq API to generate product titles, 60–90 word descriptions, and five search keywords from product attributes in a CSV file.

## Features
- Upload and preview a product CSV using Pandas.
- Validate required columns and identify missing attributes.
- Choose Premium or Friendly tone.
- Generate a title (maximum 70 characters), a 60–90 word description, and five keywords.
- Calculate title character count and description word count using Python.
- Display generated results and download them as CSV.
- Keep the Groq API key outside source code.

## Requirements
- Python 3.10 or newer
- Internet connection
- Groq API key

## Windows setup (VS Code terminal / Command Prompt)

1. Extract the ZIP file.
2. Open the extracted `Product_Catalogue_Description_Writer` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:

```bash
py -m venv .venv
```

5. Activate it:

```bash
.venv\Scripts\activate
```

If PowerShell blocks activation, run this once in that terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

6. Install packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

7. Create a `.env` file by copying `.env.example`. Add your own Groq key:

```env
GROQ_API_KEY=put_your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Do not include quotation marks around the key. Do not upload `.env` to GitHub.

8. Run the application:

```bash
streamlit run app.py
```

The app should open in your browser. If it does not, open the local URL shown in the terminal (usually `http://localhost:8501`).

## macOS / Linux commands

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your Groq API key, then run:

```bash
streamlit run app.py
```

## CSV format

The CSV must contain these exact columns:

`product_id, category, brand, material, color, size, price, features`

The assignment asks for at least 60 rows. A 60-row sample dataset is included in `data/products.csv`.

## How to use
1. Start the app.
2. Upload `data/products.csv`, or select **Load sample dataset**.
3. Select Premium or Friendly tone in the sidebar.
4. Check the preview and missing-attribute report.
5. Click **Generate descriptions for all products**.
6. Review the results and download the output CSV.

## Important notes
- The app sends only one product row at a time to the Groq API, not the entire CSV.
- Pandas/Python perform counts and validation; the language model does not calculate totals.
- The app checks title and description lengths, exactly five keywords, and unexpected numbers. These checks do not guarantee every sentence is factually correct. Manually review generated descriptions before publishing.
- Rows with missing key attributes are skipped.
- API calls require internet access and may be subject to Groq rate limits or usage limits.
- The model name is configurable through `GROQ_MODEL` in `.env`; confirm that the selected model is available to your Groq account.

## Project structure

```text
Product_Catalogue_Description_Writer/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── products.csv
├── prompts/
│   └── product_description_prompt.txt
├── docs/
│   └── architecture_diagram.txt
└── test-log.md
```

## Deployment
For Streamlit Community Cloud:
1. Push the project to GitHub without `.env`.
2. Create a Streamlit Community Cloud app and select `app.py`.
3. Add `GROQ_API_KEY` under the app's Secrets settings.
4. Optionally add `GROQ_MODEL`.
5. Deploy and test with the included CSV.

## Responsible AI
Do not claim certifications, guarantees, medical benefits, origin, or product specifications unless those attributes are explicitly provided. Review generated content manually. Do not upload personal or confidential data.
