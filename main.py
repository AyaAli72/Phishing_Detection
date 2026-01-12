# main.py
import os
import io
import re
import pandas as pd
from fastapi import FastAPI, HTTPException, Form, UploadFile, File, Depends, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Import your real evaluator
from Defense_Scripts.phishing_evaluator import PhishingEvaluator

# Load environment variables
load_dotenv()

# -------------------- FastAPI App --------------------
app = FastAPI(
    title="Ensemble Phishing Detection API",
    description="AI-powered phishing detection with dual model ensemble evaluation",
    version="2.0.0"
)

# -------------------- API Key Setup --------------------
API_KEY = os.getenv("API_KEY", "your-secret-api-key-change-this")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid or missing API Key")
    return api_key

# -------------------- CORS Middleware --------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Initialize Evaluator --------------------
evaluator = PhishingEvaluator(threshold=0.6)

# -------------------- Data Model --------------------
class EmailInput(BaseModel):
    subject: str
    sender: str
    body: str

# -------------------- Helper Function --------------------
def clean_html(content: str) -> str:
    """Remove HTML tags and normalize whitespace"""
    try:
        soup = BeautifulSoup(content, "lxml")
    except Exception:
        soup = BeautifulSoup(content, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

# -------------------- Routes --------------------
@app.get("/", response_class=HTMLResponse)
def health_check():
    """Home / health check"""
    return """
    <html>
    <head>
        <title>Phishing Detection API</title>
        <style>
            body {font-family:'Segoe UI', sans-serif; background: linear-gradient(120deg,#667eea,#764ba2); margin:0; padding:0; min-height:100vh; display:flex; justify-content:center; align-items:center;}
            .container {max-width:600px; background:#fff; padding:40px; border-radius:15px; box-shadow:0 10px 30px rgba(0,0,0,0.3);}
            h1 {text-align:center; color:#333; margin-bottom:10px;}
            .version {text-align:center; color:#666; font-size:14px; margin-bottom:30px;}
            .button {display:block; width:100%; background:#667eea; color:#fff; padding:12px; text-align:center; text-decoration:none; border-radius:8px; font-size:16px; margin:10px 0; transition:.3s;}
            .button:hover {background:#764ba2;}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🛡️ Phishing Detection API</h1>
            <div class="version">Version 2.0.0 | Dual Model Ensemble</div>
            <a class="button" href="/predict_form">📧 Test Email Detection (Web Form)</a>
            <a class="button" href="/docs">📖 API Documentation (Swagger)</a>
        </div>
    </body>
    </html>
    """

@app.post("/predict")
def predict_email(data: EmailInput):
    """Single email prediction"""
    try:
        cleaned_body = clean_html(data.body)
        result = evaluator.classify_single_email(
            subject=data.subject,
            sender=data.sender,
            body=cleaned_body
        )
        return {
            "success": True,
            "email": {
                "subject": data.subject,
                "sender": data.sender,
                "cleaned_body": cleaned_body
            },
            "analysis": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.get("/predict_form", response_class=HTMLResponse)
def predict_form():
    """HTML form for testing single email"""
    return """
    <html>
    <head>
        <title>Phishing Email Prediction Form</title>
        <style>
            body {font-family:'Segoe UI', sans-serif; background:linear-gradient(120deg,#667eea,#764ba2); margin:0; padding:20px; min-height:100vh;}
            .container {max-width:700px; margin:0 auto; background:#fff; padding:30px 40px; border-radius:15px; box-shadow:0 10px 30px rgba(0,0,0,0.3);}
            h2 {text-align:center; color:#333; margin-bottom:30px;}
            label {display:block; margin-bottom:8px; font-weight:bold; color:#555;}
            input[type=text], textarea {width:100%; padding:12px 15px; margin-bottom:20px; border-radius:8px; border:1px solid #ccc; font-size:16px;}
            .button {background:#667eea; color:#fff; padding:12px 25px; border:none; border-radius:8px; font-size:18px; cursor:pointer; width:100%;}
            .button:hover {background:#764ba2;}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>🔍 Phishing Email Detector</h2>
            <form action="/predict_form" method="post">
                <label>Subject:</label>
                <input type="text" name="subject" required>
                <label>Sender:</label>
                <input type="text" name="sender" required>
                <label>Body:</label>
                <textarea name="body" rows="10" required></textarea>
                <input class="button" type="submit" value="🛡️ Analyze Email">
            </form>
        </div>
    </body>
    </html>
    """

@app.post("/predict_form", response_class=HTMLResponse)
def predict_form_post(subject: str = Form(...), sender: str = Form(...), body: str = Form(...)):
    """Process web form submission"""
    try:
        cleaned_body = clean_html(body)
        result = evaluator.classify_single_email(subject=subject, sender=sender, body=cleaned_body)
        color = "#e74c3c" if result['result']=="PHISHING" else "#27ae60"
        emoji = "⚠️" if result['result']=="PHISHING" else "✅"
        html = f"""
        <html>
        <head>
            <title>Prediction Result</title>
            <style>
                body {{font-family:'Segoe UI',sans-serif; background:linear-gradient(120deg,#667eea,#764ba2); margin:0; padding:20px; min-height:100vh;}}
                .container {{max-width:800px; margin:0 auto; background:#fff; padding:30px 40px; border-radius:15px; box-shadow:0 10px 30px rgba(0,0,0,0.3);}}
                .result-box {{background:{color}; color:#fff; padding:20px; border-radius:10px; text-align:center; font-size:24px; font-weight:bold; margin:20px 0;}}
                .scores {{display:grid; grid-template-columns:1fr 1fr 1fr; gap:15px; margin:20px 0;}}
                .score-card {{background:#f8f9fa; padding:15px; border-radius:8px; text-align:center;}}
                .score-card .label {{font-size:12px; color:#666; margin-bottom:5px;}}
                .score-card .value {{font-size:24px; font-weight:bold; color:#333;}}
                .email-box {{background:#f0f0f5; padding:15px; border-radius:6px; overflow:auto; max-height:300px; margin-top:10px;}}
                .button {{display:inline-block; background:#667eea; color:#fff; padding:12px 25px; text-decoration:none; border-radius:8px; font-size:16px; margin:10px 5px;}}
                .button:hover {{background:#764ba2;}}
                .button-container {{text-align:center; margin-top:30px;}}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>📊 Analysis Results</h2>
                <div class="result-box">{emoji} {result['result']}</div>
                <div class="scores">
                    <div class="score-card"><div class="label">Model 1 Score</div><div class="value">{result['phishing_score_model1']}</div></div>
                    <div class="score-card"><div class="label">Model 2 Score</div><div class="value">{result['phishing_score_model2']}</div></div>
                    <div class="score-card"><div class="label">Max Score</div><div class="value">{result['max_phishing_score']}</div></div>
                </div>
                <div class="email-box"><b>Subject:</b> {subject}<br><b>Sender:</b> {sender}<br><b>Body:</b> {cleaned_body[:500]}{'...' if len(cleaned_body)>500 else ''}</div>
                <div class="button-container">
                    <a class="button" href="/predict_form">🔄 Analyze Another Email</a>
                    <a class="button" href="/">🏠 Back to Home</a>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    except Exception as e:
        return f"<p style='color:red'>Error: {str(e)}</p>"

@app.post("/predict-batch")
async def predict_batch(email_file: UploadFile = File(...), api_key: str = Depends(verify_api_key)):
    """Batch prediction from Excel (requires API key)"""
    try:
        contents = await email_file.read()
        df = pd.read_excel(io.BytesIO(contents))
        required_cols = ["sender", "subject", "body"]
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing columns: {missing}")

        results = []
        for _, row in df.iterrows():
            cleaned_body = clean_html(str(row["body"]))
            result = evaluator.classify_single_email(subject=str(row["subject"]), sender=str(row["sender"]), body=cleaned_body)
            results.append({**row.to_dict(), **result})

        result_df = pd.DataFrame(results)
        return {
            "success": True,
            "total_emails": len(result_df),
            "phishing_detected": int((result_df["result"]=="PHISHING").sum()),
            "safe_emails": int((result_df["result"]=="SAFE").sum()),
            "threshold": evaluator.threshold,
            "data": result_df.to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")

# -------------------- Run App --------------------
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
