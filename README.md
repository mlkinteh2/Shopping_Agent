# AI Shopping Assistant

A Streamlit shopping assistant that searches a local product catalog, checks review ratings, can analyze uploaded product images, and places demo orders in SQLite.

## Features

- Natural-language product search with price and organic filters
- Product rating lookup from the included sample reviews
- Product-image analysis and similar-item search using Groq vision
- Demo checkout that records orders in the local SQLite database

## Requirements

- Python 3.11 or newer
- A Groq API key for AI chat and image search

## Setup

Create and activate a virtual environment, then install dependencies:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set `GROQ_API_KEY` to your own key. Do not commit `.env` or share the key. The app defaults to Groq model `qwen/qwen3.8-27b`; set `GROQ_MODEL` in `.env` to override it with a model available to your account.

The app creates a local `store.db` with sample products and reviews on first run. To regenerate its sample product and review data, run:

```powershell
python setup_db.py
```

Then start the app:

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually <http://localhost:8501>.

## Notes

- Image search and chat make requests to Groq and require a working API key.
- Checkout only records a demo order in the local database; it does not process payment or arrange shipping.
- `setup_db.py` recreates the sample reviews when run.