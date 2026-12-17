from fastapi import FastAPI

app = FastAPI(
    title="GRIDLINE",
    description="Voice AI infrastructure incident triage and dispatch system",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {
        "project": "GRIDLINE",
        "status": "operational",
        "message": "Infrastructure incident dispatch system is starting."
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}