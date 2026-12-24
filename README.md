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

## Deploy to Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and choose **Create app**.
2. Select repository `mlkinteh2/Shopping_Agent`, branch `main`, and main file `app.py`.
3. Before deploying, open **Advanced settings → Secrets** and add your Groq key:

	```toml
	GROQ_API_KEY = "your_groq_api_key_here"
	GROQ_MODEL = "qwen/qwen3.8-27b"
	```

	Replace the placeholder with your own key in the Streamlit settings form; do not put the real key in GitHub or this README.
4. Deploy the app. The sample SQLite database is generated on first run, so no local database upload is needed.

The SQLite database on Community Cloud is temporary app storage: demo orders can be lost when the app restarts or redeploys. Use a hosted database if orders need to persist.

## Notes

- Image search and chat make requests to Groq and require a working API key.
- Checkout only records a demo order in the local database; it does not process payment or arrange shipping.
- `setup_db.py` recreates the sample reviews when run.