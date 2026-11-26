from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS
from app.schemas import HealthResponse, PredictResponse

app = FastAPI(title="Leaf Doctor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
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
async def predict(image: UploadFile = File(...)):
    # Step 1: the uploaded file is received but not analysed yet
    return MOCK_RESPONSE
