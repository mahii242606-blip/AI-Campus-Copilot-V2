
import importlib
import sys

modules = [
    "streamlit",
    "google.genai",
    "pymupdf",
    "sentence_transformers",
    "numpy",
    "reportlab",
    "pandas",
    "plotly",
    "dotenv",
    "pydantic"
]

failed = []

print("\nAI CAMPUS COPILOT V2.0")
print("Environment Verification\n")

for name in modules:

    try:
        importlib.import_module(name)
        print("OK", name)

    except Exception as exc:
        failed.append(name)
        print("FAIL", name, str(exc))

# Optional FAISS verification
try:
    import faiss
    print("OK faiss")

except (ImportError, OSError):
    print("OPTIONAL: FAISS unavailable")
    print("NumPy semantic search fallback enabled")

print()

if failed:
    print("Environment verification failed.")
else:
    print("Environment verification successful!")
    print("All required dependencies are working.")

sys.exit(bool(failed))
