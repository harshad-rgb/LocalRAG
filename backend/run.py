import os
import sys

# Ensure working directory is backend/ so all imports resolve correctly
_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)

# Embedded Python ignores PYTHONPATH when a ._pth file is present.
# Explicitly add the backend directory so the 'app' package is always found.
if _here not in sys.path:
    sys.path.insert(0, _here)

import uvicorn
from app.config import API_HOST, API_PORT

if __name__ == "__main__":
    production = os.getenv("PRODUCTION", "0") == "1"
    print(f"Starting Local RAG API on http://{API_HOST}:{API_PORT}")
    if production:
        print("Running in production mode (reload disabled)")
    else:
        print("Running in development mode (reload enabled)")
    print("Press Ctrl+C to stop")
    uvicorn.run(
        "app.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=not production,
    )
