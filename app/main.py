
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from app.security import validate_target_url
from app.automation import inspect_website

app = FastAPI(
    title="TestPilot AI",
    description="Autonomous Software Testing Platform",
    version="1.0.0"
)


class ScanRequest(BaseModel):
    url: HttpUrl


@app.get("/")
def home():
    return {
        "project": "TestPilot AI",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/v1/scan")
def scan_website(request: ScanRequest):

    target_url = str(request.url)

    try:
        validate_target_url(target_url)

        result = inspect_website(target_url)

        return {
            "success": True,
            "data": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Website inspection failed: {str(error)}"
        )
