from google import genai
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from backend.log_analyzer import analyze_log
load_dotenv()
api_key=os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)
app = FastAPI()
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
        print("Gemini API error:",e)
        gemini_analysis = "Gemini AI is temporarily unavailable. Please try again later."

    return {
    "received_log": data.log,
    "rule_based_analysis": result,
    "gemini_analysis": gemini_analysis
    }