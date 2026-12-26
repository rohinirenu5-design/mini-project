# Product Catalogue Description Writer


##about me

Name: vinothini.v
Course: Bachelor of Engineering – Information technology -b.tech IT
Batch: 2024–2028
Domain: Generative AI

I am a Computer Science and Engineering student interested in Generative AI, Python programming, and building useful applications using AI technologies.

##Skills Learned

* Python Programming
* Generative AI
* Prompt Engineering
* AI-assisted Coding
* Streamlit
* Pandas
* Groq API Integration
* Data Processing
* GitHub

## 1. Project Goal

The Product Catalogue Description Writer is a Generative AI application that analyzes product attributes and automatically generates attractive, accurate product titles, descriptions, and search keywords for online stores.

It helps online store owners save time and maintain consistent product descriptions in their preferred brand tone.

*Users:* Online store owners, e-commerce sellers, and product catalogue managers.

*Input:* Product attributes CSV file.

*Output:*
- Product title (maximum 70 characters).
- Product description (60–90 words).
- Five search keywords for each product.
- Premium and Friendly writing tones.
- Before-and-after comparison table.
- Downloadable CSV file.

### Mandatory Rules Checklist

- Accept CSV file uploads.
- Validate all required columns.
- Require at least 60 product records.
- Preview uploaded product data using Pandas.
- Identify products with missing key attributes.
- Use Groq API for AI generation.
- Generate titles within 70 characters.
- Generate descriptions between 60 and 90 words.
- Generate five search keywords per product.
- Provide Premium and Friendly tones.
- Calculate word and character counts using Python.
- Download generated results as CSV.
- Handle API errors and invalid AI responses.
- Protect the API key using environment variables or Streamlit secrets.

## 2. Dataset

*File name:* products.csv

*Minimum rows:* 60

*Dataset source:* Synthetic data or public datasets such as Kaggle.

























https://github.com/user-attachments/assets/9a91daa6-585f-4c1b-8e4a-74fbf3ee459b









### Dataset Columns

| Column | Description |
|---|---|
| product_id | Unique product ID |
| category | Product category |
| brand | Brand name |
| material | Product material |
| color | Product colour |
| size | Product size or dimensions |
| price | Product price in INR |
| features | Product features separated by semicolons |

## 3. Step-by-Step Data Flow

1. The user uploads the product CSV file.
2. Streamlit displays the uploaded dataset.
3. Pandas validates the required columns.
4. Pandas checks missing product attributes.
5. The user selects the preferred writing tone (Premium or Friendly).
6. Python selects the required product information.
7. The selected product attributes are sent to the Groq API.
8. Groq AI generates a product title, description, and five search keywords.
9. Python validates the generated title and description lengths.
10. Python checks whether the generated content contains unsupported product attributes.
11. Pandas calculates character counts and word counts.
12. Streamlit displays the generated results.
13. The user downloads the final product catalogue as a CSV file.

## 4. Components and Tools

| Component | Tool | Purpose |
|---|---|---|
| Frontend | Streamlit | User interface |
| Programming | Python | Application development |
| Data Processing | Pandas | CSV handling and calculations |
| Generative AI | Groq API | Product content generation |
| Dataset | CSV | Store product attributes |
| Environment | Python-dotenv | Secure API key management |
| Deployment | Streamlit Community Cloud | Online application hosting |
| Version Control | GitHub | Project storage and management |

## 5. AI vs Python Responsibilities

### Python / Pandas

- Validate uploaded CSV files.
- Check required columns.
- Identify missing product attributes.
- Calculate word counts.
- Calculate character counts.
- Validate title length.
- Validate description length.
- Filter and process product records.
- Export generated results to CSV.













<img width="1024" height="1536" alt="Product Catalogue Architecture Flowchart (2)" src="https://github.com/user-attachments/assets/27bdf477-6102-4b75-8a64-8a0173acdd21" />


### Groq AI

- Generate attractive product titles.
- Write product descriptions.
- Generate five search keywords.
- Maintain the selected writing tone.
- Create consistent product catalogue content.

*Important:* All calculations and validations are performed using Python. Groq AI is used only for generating product content.

## 6. System Architecture Diagram

The architecture explains how the user, Streamlit application, Python processing, Groq API, Pandas, and CSV dataset interact with each other.

             USER / STORE OWNER
                     |
                     v
             STREAMLIT FRONTEND
                     |
                     v
              CSV FILE UPLOAD
                     |
                     v
              PANDAS PROCESSING
                     |
          +----------+----------+
          |                     |
          v                     v
     DATA VALIDATION       MISSING DATA
          |                     |
          +----------+----------+
                     |
                     v
             TONE SELECTION
           (Premium / Friendly)
                     |
                     v
             PYTHON PROCESSING
                     |
                     v
                GROQ API
              (Generative AI)
                     |
                     v
          PRODUCT CONTENT GENERATION
                     |
          +----------+----------+
          |          |          |
          v          v          v
        TITLE   DESCRIPTION  KEYWORDS
          |          |          |
          +----------+----------+
                     |
                     v
           PYTHON VALIDATION
                     |
                     v
          WORD AND CHARACTER COUNTS
                     |
                     v
             STREAMLIT RESULTS
                     |
                     v
          GENERATED CSV DOWNLOAD




## 7. AI Workflow and Prompt

The application uses the Groq API to generate product catalogue content from the uploaded product attributes.

### Prompt

"You are an expert e-commerce product description writer.

Generate an attractive product title, product description, and five search keywords using only the product attributes provided.

Rules:
1. The product title must not exceed 70 characters.
2. The description must contain 60–90 words.
3. Generate exactly five search keywords.
4. Do not invent product specifications.
5. Do not include attributes that are not present in the input.
6. Maintain the selected writing tone.
7. Return the output in a structured format."

### Available Writing Tones

*Premium Tone:*

Creates professional, elegant, and sophisticated product descriptions.

*Friendly Tone:*

Creates simple, attractive, and customer-friendly product descriptions.

## 8. Testing and Improvement

The application is tested using at least 10 different product inputs.

### Test Cases

1. Normal product with all attributes.
2. Product with missing brand.
3. Product with missing material.
4. Product with missing colour.
5. Product with only two attributes.
6. Product with a very long brand name.
7. Product with multiple features.
8. Product with an invalid CSV file.
9. Empty CSV file.
10. Product with special characters.

### Testing Requirements

- Record Pass or Fail in test-log.md.
- Check title character limits.
- Check description word limits.
- Verify five search keywords.
- Review at least 10 generated descriptions manually.
- Make one prompt improvement and test again.
- Handle invalid AI responses and API errors.

## 9. Responsible AI

- Generate descriptions using only the provided product attributes.
- Avoid false or unverifiable product claims.
- Do not generate unsupported specifications.
- Verify AI-generated content before publishing.
- Do not upload personal or confidential information.
- Keep the Groq API key secure.
- Review generated descriptions manually.

## 10. Project Folder Structure

text
Product-Catalogue-Description-Writer/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
|
|-- data/
|   |-- products.csv
|
|-- prompts/
|   |-- product_description_prompt.txt
|
|-- docs/
|   |-- architecture_diagram.png
|
|-- test-log.md


## 11. Deployment

The application is deployed using Streamlit Community Cloud.

Deployment Steps:

1. Create a GitHub repository.
2. Upload all project files.
3. Add the required dependencies in requirements.txt.
4. Connect the GitHub repository to Streamlit Community Cloud.
5. Add GROQ_API_KEY in Streamlit App Secrets.
6. Deploy the application.
7. Test the application using the sample CSV file.
8. Share the live application link.

*Security:* Never upload the actual API key to GitHub.

## 12. Expected Results

The Product Catalogue Description Writer successfully converts product attribute data into attractive and consistent product catalogue content.

The application provides:

- Automatic product title generation.
- AI-powered product descriptions.
- Five search keywords per product.
- Premium and Friendly writing styles.
- Product data validation.
- Word and character count analysis.
- CSV download functionality.

## 13. Conclusion

The Product Catalogue Description Writer is a Generative AI-based application designed to simplify product content creation for online stores.

By combining Python, Pandas, Streamlit, and the Groq API, the application generates accurate and consistent product descriptions from structured product data.

This project reduces manual writing effort, saves time, and improves the quality of online product catalogues.

## 14. References

1. Streamlit Documentation – https://docs.streamlit.io/
2. Groq API Documentation – https://console.groq.com/docs
3. Pandas Documentation – https://pandas.pydata.org/docs/
4. Python Documentation – https://docs.python.org/3/
5. GitHub Documentation – https://docs.github.com/

## Responsible AI
Do not claim certifications, guarantees, medical benefits, origin, or product specifications unless those attributes are explicitly provided. Review generated content manually. Do not upload personal or confidential data.
