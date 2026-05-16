import os
import sys
import platform

# Ensure working directory is backend/ so all imports resolve correctly
_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)

# Embedded Python ignores PYTHONPATH when a ._pth file is present.
# Explicitly add the backend directory so the 'app' package is always found.
if _here not in sys.path:
    sys.path.insert(0, _here)

import uvicorn
from app.config import API_HOST, API_PORT


def _env_flag(name: str):
    value = os.getenv(name)
    if value is None:
        return None
    return value.strip().lower() in {"1", "true", "yes", "on"}


def should_enable_reload() -> bool:
    explicit_reload = _env_flag("UVICORN_RELOAD")
    if explicit_reload is not None:
        return explicit_reload

    production = _env_flag("PRODUCTION")
    if production:
        return False

    # Windows reload is unstable in this environment due to multiprocessing
    # permission errors, so make it opt-in instead of default.
    if platform.system() == "Windows":
        return False

    return True


if __name__ == "__main__":
    reload_enabled = should_enable_reload()
    print(f"Starting Local RAG API on http://{API_HOST}:{API_PORT}")
    if reload_enabled:
        print("Running in development mode (reload enabled)")
    else:
        print("Running in stable mode (reload disabled)")
    print("Press Ctrl+C to stop")
    uvicorn.run(
        "app.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=reload_enabled,
    )
