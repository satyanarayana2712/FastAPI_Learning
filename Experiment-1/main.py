from fastapi import FastAPI

app = FastAPI(
    title="Minimal FastAPI App",
    description="Experiment 1: A minimal API for the FastAPI Lab",
    version="1.0.0",
)

@app.get("/")
def read_root():
    return {"message": "Welcome to FastAPI"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
