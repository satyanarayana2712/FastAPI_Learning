from fastapi import FastAPI
app = FastAPI(title="My First FastApi App",description="A minimal API for the FastApi Lab",version="1.0.0")
@app.get("/")
def read_root():
    return{"message":"welcome to FastApi"}
@app.get("/health")
def health_check():
    return {"status":"ok"}
