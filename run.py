"""
AI Resume Generator — Entry Point
Run: python run.py
Then open http://localhost:8000 in your browser.
"""

import uvicorn


def main():
    print("=" * 50)
    print("  AI Resume Generator")
    print("  Open http://localhost:8000 in your browser")
    print("=" * 50)
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
