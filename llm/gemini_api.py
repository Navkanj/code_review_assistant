import os, json
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are a senior software engineer performing a code review.
Evaluate the provided files for readability, modularity, potential bugs, security and performance issues, and provide improvement suggestions.
Return valid JSON with keys: summary, readability, modularity, potential_bugs, security_performance, improvement_suggestions.
Each key should map to an array of objects with file, start_line, end_line, issue, severity, suggestion where applicable.
Keep the JSON concise."""

def _clean_json(text):
    import re, json
    # remove code fences like ```json or ```
    text = re.sub(r'```[a-zA-Z]*', '', text).strip('` \n')
    try:
        return json.loads(text)
    except:
        try:
            m = re.search(r'\{[\\s\\S]*\}$', text)
            if m:
                return json.loads(m.group(0))
        except:
            pass
    return {"summary": text[:1000]}

def review_code(files_data):
    file_text = ""
    for f in files_data:
        file_text += f"\nFile: {f['filename']}\n```\n{f['content'][:4000]}\n```\n"
    prompt = SYSTEM_PROMPT + "\n" + file_text
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)
    text = getattr(response, 'text', str(response))
    return _clean_json(text)
