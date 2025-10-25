# Juris Assistant

Juris Assistant is a Django-based tool to search and analyze public case law from CENDOJ.
It automates keyword searches, downloads judgments as PDF, extracts text, summarizes with an LLM, and exports results to CSV and a formatted PDF report.

## Features
- Keyword search on CENDOJ via Selenium.
- PDF text extraction using PyMuPDF.
- LLM post-processing (OpenAI API) to extract fields and a short summary.
- Exports to CSV and PDF (with header, page numbers, and the user query).
- Clean logging in the scraper (plain print() statements — no icons).
- Web interface entirely in Spanish, designed for legal professionals in Spain.

## Architecture / Flow
1. The user types legal keywords in the web UI (Django).
2. The scraper (Selenium) opens CENDOJ, finds judgments, and downloads the embedded PDF.
3. PyMuPDF extracts raw text from the PDF.
4. The LLM extracts structured fields (date, court, city, article, holding, Supreme Court citation) and a concise summary.
5. The app shows a short preview and allows exporting to CSV and PDF.

## Project Structure
```
juris-assistant/
├─ manage.py
├─ juris_assistant/                 # Django project settings
└─ jurisearch/                      # Main app
   ├─ views.py
   ├─ urls.py
   ├─ forms.py
   ├─ utils/
   │  ├─ cendoj_scraper.py          # Selenium-based scraping + PDF download
   │  ├─ llm_summary.py             # LLM extraction and normalization
   │  ├─ csv_writer.py              # CSV writer
   │  └─ pdf_writer.py              # PDF report generator
   └─ templates/jurisearch/
      ├─ base.html
      ├─ index.html
      └─ done.html
```

## Setup
- Python 3.10+ (3.11/3.12 recommended).
- Google Chrome or Chromium installed (required by Selenium).

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Create a .env file in the project root:
```
OPENAI_API_KEY=sk-...
# Optional
MAX_ITEMS=5
```

## Run
```bash
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/.

## Usage
1. Enter legal keywords (e.g., "pensión de alimentos", "custodia compartida").
2. Click Buscar.
3. Review the preview rows (Fecha, Tribunal, Ciudad, Artículo, Fallo, Cita TS, Enlace, Resumen).
4. Download CSV or PDF.

## Outputs
- media/sentencias.csv — tabular export.
- media/sentencias.pdf — formatted report (header, page numbers, user query).

## Tech Stack
- Django, Selenium, webdriver-manager
- requests, PyMuPDF (fitz)
- reportlab
- python-dotenv
- OpenAI API (LLM)

## Troubleshooting
- Selenium does not filter by keyword: ensure both the visible and the hidden fields are filled and the native form submit is used.
- ChromeDriver issues: webdriver-manager is included; check your local Chrome/Chromium version.
- Empty PDF text: scanned PDFs (images) are not OCR’d by PyMuPDF.
- 401 from OpenAI: verify OPENAI_API_KEY and billing/project activation.

## License
MIT License — see LICENSE.

## Author
Antonio Samuel Cantarero Malagón

Developed as part of the Master’s Thesis in Data Science (Evolve, 2025).
