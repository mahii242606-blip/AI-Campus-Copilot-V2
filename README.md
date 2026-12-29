# AI Campus Copilot V2.0 — Advanced Edition
Python 3.11 recommended. Open this folder in VS Code.

## Windows PowerShell
```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501 and enter your Gemini key in the sidebar. Choose an available multimodal Gemini model. Check quota and pricing first. The first PDF indexing downloads all-MiniLM-L6-v2 and may take several minutes.

## Architecture
Streamlit UI -> Gemini streaming / structured quiz / multimodal image requests. PDF -> PyMuPDF -> overlapping chunks -> Sentence Transformers -> normalized vectors -> FAISS inner product -> relevant excerpts -> Gemini with source labels. Quiz scores and response history -> Pandas / Plotly. Notes -> ReportLab PDF or Markdown.

## Privacy and limits
Session-only history and scores; no database or authentication. Use non-personal academic material. Relevant document excerpts and uploaded images are sent to Gemini. PDF retrieval is English-oriented; scanned PDFs require OCR externally. PDF notes support Latin text; use Markdown for Telugu. AI outputs and citations need verification. No official college integration.

## Deployment
Push this folder to GitHub without .env or venv. In Streamlit Community Cloud select app.py, Python 3.11, and deploy. Users enter their own key. CPU embedding model needs memory and network access; hosting limits may require a larger host. Deployment not performed.

## Testing checklist
Launch without key; navigate all eight cards; enter key; test two-turn chat; index a text PDF and verify cited page; generate notes and open PDF; generate quiz and score once; inspect analytics; analyze a diagram; create study plan; generate career guidance. Check invalid key, empty inputs and scanned PDF.

Developer: Mahendra Mamillapalli.

## Modular layout
`app.py` handles navigation, shared session state and streaming display. `assets/style.css` contains the theme. Each feature has its own `core/` module; `ai_engine.py` centralizes Gemini calls. `data/` is reserved for optional local materials; no data is bundled.

After installing dependencies, run `python test_setup.py` and `python -m unittest discover -s tests -v`. These tests do not require an API key or model download. Live integration and browser testing remain necessary.
Copy `.env.example` to `.env` if you prefer local environment configuration. Never commit secrets or the virtual environment.
