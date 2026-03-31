import os
import sys

# Ensure working directory is backend/ so all imports resolve correctly
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import uvicorn
from app.config import API_HOST, API_PORT

if __name__ == "__main__":
    print(f"Starting Local RAG API on http://{API_HOST}:{API_PORT}")
    print("Press Ctrl+C to stop")
    uvicorn.run("app.main:app", host=API_HOST, port=API_PORT, reload=True)
