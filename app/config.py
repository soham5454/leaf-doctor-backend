import os

# Comma-separated list of frontend URLs allowed to call the API
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

# No default value and never hardcoded. Set it in the environment only.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
