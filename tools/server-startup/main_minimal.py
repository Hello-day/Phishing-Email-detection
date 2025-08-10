"""
Minimal FastAPI Application for Testing
Stripped down version to isolate host header issue
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create minimal app
app = FastAPI(title="Minimal Test App")

# Add only CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Minimal app working", "status": "ok"}

@app.get("/api/v1/")
async def api_root():
    return {"message": "API working", "version": "1.0"}

@app.post("/api/v1/auth/login")
async def login():
    return {"message": "Login endpoint working", "access_token": "test-token"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
