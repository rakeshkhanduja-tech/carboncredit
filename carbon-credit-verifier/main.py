from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pipelines.verify_credit import VerificationPipeline

app = FastAPI(title="Carbon Credit Verification API")
pipeline = VerificationPipeline()

class VerifyRequest(BaseModel):
    project_id: str
    registry: str = "Verra"

@app.get("/")
async def root():
    return {"message": "Carbon Credit Verification API is Online"}

@app.post("/verify")
async def verify_project(request: VerifyRequest):
    try:
        results = pipeline.run(request.project_id, request.registry)
        if "error" in results:
            raise HTTPException(status_code=404, detail=results["error"])
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
