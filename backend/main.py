import json
from backend.database import save_log, get_logs
from google import genai
import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from backend.log_analyzer import analyze_log
load_dotenv()
api_key=os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)
app = FastAPI()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Something went wrong. Please try again later."}
    )
class LogRequest(BaseModel):
    log:str
@app.get("/")
def home():
    return {"message": "Welcome to DevOpsMate!"}
@app.get("/health")
def health():
    return {"status": "Backend is running"}
@app.post("/analyze")
def analyze(data: LogRequest):
    logger.info("Received a log analysis request")
    if not data.log.strip():
        raise HTTPException(
            status_code=400,
            detail="Log cannot be empty"
    )
    result = analyze_log(data.log)
    prompt = f"""
You are DevOpsMate, a DevOps troubleshooting assistant.

Original error log:
{data.log}

Preprocessed analysis:
{result}

Explain:
1. What the error means.
2. Its possible causes.
3. How to troubleshoot it.
4. Possible solutions.

Keep the explanation beginner-friendly.
"""
    try:

        gemini_response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
)
        gemini_analysis=gemini_response.text
    except Exception as e:
        logger.error("Gemini API error: %s", e)
        gemini_analysis = "Gemini AI is temporarily unavailable. Please try again later."
    logger.info("Log analysis completed successfully")
    save_log(
    data.log,
    json.dumps(result),
    gemini_analysis
)
    return {
    "received_log": data.log,
    "rule_based_analysis": result,
    "gemini_analysis": gemini_analysis
    }
@app.get("/history")
def history():
    logs = get_logs()
    return {"history": logs}