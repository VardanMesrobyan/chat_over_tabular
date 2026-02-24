## Project setup

- **Python version**: Use Python 3.10+.
- **Create and activate a virtual environment** (recommended):

```bash
cd c:\chat_over_tabular
python -m venv venv
venv\Scripts\activate
```

- **Install dependencies**:

```bash
pip install -r requirements.txt
```

## Configure environment variables

- Create a `.env` file in the **project root** (`c:\chat_over_tabular`), next to `src/`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_TEMPERATURE=0
```

- Do **not** put quotes around the values and do not add comments on the same line.
- The same `.env` is used by both `main.py` and the Streamlit app.

## Running from the command line (CLI)

From the project root (with the venv activated if you use one):

```bash
cd c:\chat_over_tabular
python src\main.py
```

- The script will:
  - Load the Excel files from the `data/` folder via `loader.py`.
  - Build the agent with tools over the tables.
  - Prompt you to type a question and print the answer.

## Running the Streamlit app

Run Streamlit using the **same Python environment** where you installed the dependencies:

```bash
cd c:\chat_over_tabular
python -m streamlit run src/app.py
```

Then open the URL shown in the terminal (by default `http://localhost:8501`).

The app will:

- Load the Excel tables.
- Build the agent.
- Let you type a question and see the answer in a text area.

If you see an error about `groq` not being installed:

- You are likely using a different Python for Streamlit.
- Install and run with the same interpreter:

```bash
python -m pip install groq
python -m streamlit run src/app.py
```

## Data files

- Place your Excel files in a `data/` folder in the project root:
  - `data/Clients.xlsx`
  - `data/Invoices.xlsx`
  - `data/InvoiceLineItems.xlsx`
- The column names and types should match what `loader.py` and `retrieval.py` expect.

## Suggestions before pushing to GitHub

- **API keys and secrets**
  - Make sure `.env` is **not committed**. Add this to a `.gitignore` file if you don’t already have one:

```gitignore
.env
data/*
venv/
__pycache__/
*.pyc
.streamlit/
```

  - Remove any real API keys from `.env` and use a placeholder value before sharing the repo.
  - Consider rotating your Groq API key once you’ve verified everything works.

- **Data privacy**
  - If the Excel files contain real client/financial data, **do not commit them**.
  - Instead, add:
    - A `data/README.md` describing the expected schema.
    - Optional small anonymized or fake sample files for testing.

- **Documentation**
  - Keep this `instructions.md` in the repo and also add a short `README.md` that explains:
    - What the project does.
    - How to run the CLI and Streamlit app.
    - High-level description of the data and tools.

- **Code and dependencies**
  - Ensure `requirements.txt` is up to date by reinstalling in a clean venv:

```bash
pip install -r requirements.txt
```

  - Optionally add a `LICENSE` file if you plan to make the repo public.
  - Run a quick style/quality pass (e.g. `ruff`, `black`, or `flake8`) if you use them.

- **GitHub push checklist**
  - `.env` and real `data/` excluded via `.gitignore`.
  - `src/` code, `requirements.txt`, and `instructions.md` committed.
  - Project runs with:
    - `python src\main.py`
    - `python -m streamlit run src/app.py`

