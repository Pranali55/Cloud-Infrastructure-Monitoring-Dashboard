from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from botocore.exceptions import BotoCoreError, ClientError
from app.config import settings
from app.services.monitor import get_dashboard

app = FastAPI(title=settings.app_name, version="1.0.0",
              description="Read-only AWS infrastructure inventory and CloudWatch alarm dashboard.")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/static/index.html")

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}

@app.get("/api/dashboard", tags=["Monitoring"])
def dashboard():
    try:
        return get_dashboard()
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"AWS request failed: {exc.__class__.__name__}")
