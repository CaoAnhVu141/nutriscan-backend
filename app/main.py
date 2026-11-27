from fastapi import FastAPI

app = FastAPI(title="NutriScan API", version="0.1.0")


@app.get("/health", tags=["system"])
async def health() -> dict:
    return {"status": "ok"}
