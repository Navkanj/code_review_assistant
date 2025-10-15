# Code Review Assistant (Gemini 2.5 Flash)

## Setup
1. Copy `.env.example` to `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_key_here
```
2. Create virtualenv and install:
```
pip install -r requirements.txt
```
3. Run the app:
```
uvicorn main:app --reload
```
4. Open `http://127.0.0.1:8000` and upload code files to generate a report.

No database is used. Reports are saved to the `reports/` folder as JSON files.
