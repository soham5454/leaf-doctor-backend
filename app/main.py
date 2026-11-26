import io
from PIL import Image
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import ALLOWED_ORIGINS, MAX_UPLOAD_MB
from app.schemas import HealthResponse, PredictResponse

app = FastAPI(title="Leaf Doctor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    error_message = (
        exc.detail.get("error", str(exc.detail))
        if isinstance(exc.detail, dict)
        else exc.detail
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": error_message},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "An internal server error occurred."},
    )


# Fixed mock response for Step 1. Replaced by the real model in later steps.
MOCK_RESPONSE = {
    "disease": "Tomato_Early_blight",
    "display_name": "Tomato Early Blight",
    "confidence": 87.3,
    "status": "confident",
    "top_predictions": [
        {"label": "Tomato Early Blight", "confidence": 87.3},
        {"label": "Tomato Healthy", "confidence": 9.1},
        {"label": "Tomato Late Blight", "confidence": 3.6},
    ],
    "guidance": {
        "symptoms": ["Dark concentric rings on older leaves"],
        "treatment": ["Remove infected leaves", "Apply copper-based fungicide"],
        "prevention": ["Water at the base of the plant", "Rotate crops yearly"],
    },
}


@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "model_loaded": False}


@app.post("/predict", response_model=PredictResponse)
async def predict(image: UploadFile | None = File(None)):
    # 1. Missing image field validation
    if image is None or not image.filename:
        raise HTTPException(
            status_code=400,
            detail="Please choose a photo of a leaf.",
        )

    # 2. Content type validation
    content_type = (
        image.content_type.split(";")[0].strip().lower()
        if image.content_type
        else ""
    )
    if content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG photos are supported.",
        )

    # 3. File size validation
    contents = await image.read()
    if len(contents) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"The photo is too large. Please use one under {MAX_UPLOAD_MB} MB.",
        )

    # 4. Image integrity check using Pillow
    try:
        img = Image.open(io.BytesIO(contents))
        img.verify()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="We could not read this image. Please try another photo.",
        )

    return MOCK_RESPONSE
