"""
Master build script for LocalRAG-Setup.exe.

Run from project root:  python installer/build_installer.py

Prerequisites (developer's machine only):
  - Windows 10/11
  - Python 3.x with pip (the dev environment Python)
  - Node.js (for npm run build)
  - Inno Setup 6 installed at C:\\Program Files (x86)\\Inno Setup 6\\
  - pip install pyinstaller pillow huggingface_hub sentence_transformers

Internet required for first build (downloads embedding model + embedded Python).
Subsequent builds skip the download if installer/models_cache/ and installer/python/ exist.
"""

import os
import sys
import shutil
import subprocess
import zipfile
import urllib.request
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT         = Path(__file__).parent.parent.resolve()
INSTALLER    = ROOT / "installer"
PAYLOAD      = INSTALLER / "payload"
PYTHON_DIR   = INSTALLER / "python"
CACHE_DIR    = INSTALLER / "models_cache"
LAUNCHER_SRC = INSTALLER / "launcher" / "launcher.py"
ASSETS_DIR   = INSTALLER / "assets"
ISS_FILE     = INSTALLER / "setup.iss"
ISCC         = Path(r"C:\Program Files (x86)\Inno Setup 6\iscc.exe")

FRONTEND_DIR = ROOT / "frontend"
BACKEND_DIR  = ROOT / "backend"
MODELS_DIR   = ROOT / "models"
BIN_DIR      = ROOT / "build" / "bin" / "Release"

# Embedded Python 3.11.9 (64-bit) — official portable zip
PYTHON_ZIP_URL   = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
PYTHON_ZIP_LOCAL = INSTALLER / "python-3.11.9-embed-amd64.zip"

EMBEDDING_MODEL  = "sentence-transformers/all-roberta-large-v1"
VCREDIST_URL     = "https://aka.ms/vs/17/release/vc_redist.x64.exe"
VCREDIST_LOCAL   = INSTALLER / "vc_redist.x64.exe"


# ── Helpers ────────────────────────────────────────────────────────────────────

def run(cmd, cwd=None, env=None):
    """Run a shell command, stream output, raise on failure."""
    print(f"\n$ {' '.join(str(c) for c in cmd)}")
    # On Windows, .cmd files (npm, pip) require shell=True to be found
    result = subprocess.run(cmd, cwd=cwd, env=env, shell=(os.name == "nt"))
    if result.returncode != 0:
        print(f"\n[Error] Command failed with exit code {result.returncode}")
        sys.exit(result.returncode)


def header(msg):
    print(f"\n{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}")


# ── Step 0: Download VC++ Redistributable ─────────────────────────────────────

def step0_download_vcredist():
    header("Step 0/7: Downloading Visual C++ Redistributable")
    if VCREDIST_LOCAL.exists():
        print(f"  vc_redist.x64.exe already downloaded — skipping.")
        return
    print(f"  Downloading from Microsoft (~25 MB)...")
    urllib.request.urlretrieve(VCREDIST_URL, VCREDIST_LOCAL)
    print(f"  Downloaded: {VCREDIST_LOCAL}")


# ── Step 1: Build React frontend ───────────────────────────────────────────────

def step1_build_frontend():
    header("Step 1/7: Building React frontend")
    dist = FRONTEND_DIR / "dist"
    run(["npm", "run", "build"], cwd=FRONTEND_DIR)
    if not dist.exists():
        print("[Error] frontend/dist/ not found after npm build")
        sys.exit(1)
    print(f"  Frontend built: {dist}")


# ── Step 2: Download embedding model ──────────────────────────────────────────

def step2_download_embedding_model():
    header("Step 2/7: Pre-caching embedding model (all-roberta-large-v1)")
    if CACHE_DIR.exists() and any(CACHE_DIR.rglob("config.json")):
        print(f"  Model already cached at {CACHE_DIR} — skipping download.")
        return

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"  Downloading {EMBEDDING_MODEL} to {CACHE_DIR} ...")
    print("  This is ~430 MB and may take several minutes.")

    env = os.environ.copy()
    env["HF_HOME"] = str(CACHE_DIR)
    env["SENTENCE_TRANSFORMERS_HOME"] = str(CACHE_DIR)
    env["TRANSFORMERS_CACHE"] = str(CACHE_DIR)

    run([
        sys.executable, "-c",
        (
            "from sentence_transformers import SentenceTransformer; "
            f"SentenceTransformer('{EMBEDDING_MODEL}')"
        ),
    ], env=env)
    print(f"  Embedding model cached.")


# ── Step 3: Set up embedded Python 3.11 ───────────────────────────────────────

def step3_setup_embedded_python():
    header("Step 3/7: Setting up embedded Python 3.11")
    if PYTHON_DIR.exists() and (PYTHON_DIR / "python.exe").exists():
        print(f"  Embedded Python already at {PYTHON_DIR} — skipping.")
        return

    if not PYTHON_ZIP_LOCAL.exists():
        print(f"  Downloading {PYTHON_ZIP_URL} ...")
        urllib.request.urlretrieve(PYTHON_ZIP_URL, PYTHON_ZIP_LOCAL)

    PYTHON_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(PYTHON_ZIP_LOCAL, "r") as z:
        z.extractall(PYTHON_DIR)
    print(f"  Extracted to {PYTHON_DIR}")

    # Patch python3xx._pth to enable site-packages
    pth_files = list(PYTHON_DIR.glob("python3*._pth"))
    for pth in pth_files:
        content = pth.read_text()
        patched = content.replace("#import site", "import site")
        if "Lib\\site-packages" not in patched:
            patched += "\nLib\\site-packages\n"
        pth.write_text(patched)
        print(f"  Patched {pth.name}")

    print(f"  Embedded Python ready.")


# ── Step 4: Install pip packages into embedded Python ─────────────────────────

def step4_install_packages():
    header("Step 4/7: Installing pip packages into embedded Python")
    site_packages = PYTHON_DIR / "Lib" / "site-packages"

    if site_packages.exists() and any(site_packages.iterdir()):
        print("  Packages already installed — skipping.")
        return

    get_pip = INSTALLER / "get-pip.py"
    if not get_pip.exists():
        print("  Downloading get-pip.py ...")
        urllib.request.urlretrieve(
            "https://bootstrap.pypa.io/get-pip.py",
            get_pip
        )
    run([str(PYTHON_DIR / "python.exe"), str(get_pip)])

    requirements = BACKEND_DIR / "requirements.txt"
    run([
        str(PYTHON_DIR / "python.exe"), "-m", "pip", "install",
        "-r", str(requirements),
        "--no-warn-script-location",
    ])
    print("  All packages installed into embedded Python.")


# ── Step 5: Build LocalRAG.exe with PyInstaller ───────────────────────────────

def step5_build_launcher():
    header("Step 5/7: Building LocalRAG.exe with PyInstaller")
    dist_dir = INSTALLER / "launcher" / "dist"
    launcher_exe = dist_dir / "LocalRAG.exe"

    if launcher_exe.exists():
        print(f"  LocalRAG.exe already built — skipping. Delete {dist_dir} to rebuild.")
        return

    run([
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--console",
        "--name", "LocalRAG",
        "--icon", str(ASSETS_DIR / "icon.ico"),
        "--distpath", str(dist_dir),
        "--workpath", str(INSTALLER / "launcher" / "build"),
        "--specpath", str(INSTALLER / "launcher"),
        str(LAUNCHER_SRC),
    ])

    if not launcher_exe.exists():
        print("[Error] PyInstaller did not produce LocalRAG.exe")
        sys.exit(1)
    print(f"  Built: {launcher_exe}")


# ── Step 6: Assemble payload ───────────────────────────────────────────────────

def step6_assemble_payload():
    header("Step 6/7: Assembling installer payload")

    if PAYLOAD.exists():
        shutil.rmtree(PAYLOAD)
    PAYLOAD.mkdir(parents=True)

    copies = [
        (INSTALLER / "launcher" / "dist" / "LocalRAG.exe", "LocalRAG.exe"),
        (PYTHON_DIR,                                        "python"),
        (BACKEND_DIR,                                       "app/backend"),
        (FRONTEND_DIR / "dist",                            "app/frontend/dist"),
        (MODELS_DIR,                                        "models"),
        (CACHE_DIR,                                         "models_cache"),
    ]

    # Add bin directory (llama-server.exe and DLLs)
    if BIN_DIR.exists():
        copies.append((BIN_DIR, "bin"))
    else:
        alt_bin = ROOT / "bin"
        if alt_bin.exists():
            copies.append((alt_bin, "bin"))
        else:
            print(f"[Warning] bin directory not found at {BIN_DIR} or {ROOT / 'bin'}")
            print("  Manually copy llama-server.exe and DLLs to installer/payload/bin/")

    for src, rel_dst in copies:
        src = Path(src)
        dst = PAYLOAD / rel_dst
        if not src.exists():
            print(f"[Warning] Source not found, skipping: {src}")
            continue
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        print(f"  Copied: {rel_dst}")

    print(f"  Payload assembled at {PAYLOAD}")


# ── Step 7: Run Inno Setup ─────────────────────────────────────────────────────

def step7_run_inno_setup():
    header("Step 7/7: Compiling installer with Inno Setup 6")
    if not ISCC.exists():
        print(f"[Error] Inno Setup not found at {ISCC}")
        print("  Install from https://jrsoftware.org/isdl.php")
        sys.exit(1)

    output_dir = INSTALLER / "output"
    output_dir.mkdir(exist_ok=True)

    run([str(ISCC), str(ISS_FILE)])

    installer_out = output_dir / "LocalRAG-Setup.exe"
    if installer_out.exists():
        size_mb = installer_out.stat().st_size / (1024 * 1024)
        print(f"\n  SUCCESS: {installer_out} ({size_mb:.0f} MB)")
    else:
        print("[Error] LocalRAG-Setup.exe not found after Inno Setup compile")
        sys.exit(1)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("\nLocal RAG — Windows Installer Build Script")
    print(f"Project root: {ROOT}")

    # Auto-generate assets if missing
    if not (ASSETS_DIR / "icon.ico").exists():
        print("\nAssets not found. Generating them first...")
        run([sys.executable, str(ASSETS_DIR / "generate_assets.py")])

    step0_download_vcredist()
    step1_build_frontend()
    step2_download_embedding_model()
    step3_setup_embedded_python()
    step4_install_packages()
    step5_build_launcher()
    step6_assemble_payload()
    step7_run_inno_setup()

    print("\n" + "="*60)
    print("  Build complete!")
    print(f"  Installer: installer/output/LocalRAG-Setup.exe")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
