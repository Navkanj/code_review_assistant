from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os, json
from llm.gemini_api import review_code

app = FastAPI()
templates = Jinja2Templates(directory="templates")
os.makedirs("reports", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload", response_class=HTMLResponse)
async def upload(request: Request, file: UploadFile = File(...)):
    content = (await file.read()).decode(errors="ignore")
    files_data = [{"filename": file.filename, "content": content}]
    review = review_code(files_data)

    filename_base = os.path.splitext(file.filename)[0]
    report_path = f"reports/{filename_base}_report.json"

    with open(report_path, "w") as fp:
        json.dump(review, fp, indent=2)

    return RedirectResponse(url=f"/report/{filename_base}", status_code=303)

@app.get("/report/{file_base}", response_class=HTMLResponse)
def get_report(request: Request, file_base: str):
    report_path = f"reports/{file_base}_report.json"
    if not os.path.exists(report_path):
        return HTMLResponse(content="Report not found", status_code=404)

    with open(report_path) as f:
        report = json.load(f)

    return templates.TemplateResponse(
        "report.html",
        {"request": request, "report": report, "job_id": file_base}
    )

@app.get("/api/reviews")
def api_list_reports():
    items = [
        os.path.splitext(f)[0].replace("_report", "")
        for f in os.listdir("reports")
        if f.endswith("_report.json")
    ]
    return {"reports": items}

@app.get("/api/reports/{file_base}")
def api_get_report(file_base: str):
    report_path = f"reports/{file_base}_report.json"
    if not os.path.exists(report_path):
        return {"error": "Report not found"}

    with open(report_path) as f:
        report = json.load(f)
    return {"report": report}
