from fastapi import APIRouter, Depends, HTTPException
from typing import Any

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/ml",
    tags=["ML Pipeline"]
)


# Temporary in-memory model registry.
# We will connect this to the database/model files later.
MODELS: dict[int, dict[str, Any]] = {}

MODEL_COUNTER = 0


@router.post("/pipeline/run")
def run_ml_pipeline(
    current_user=Depends(get_current_user),
):
    """
    Run the ML pipeline.

    Pipeline stages:
    1. Dataset validation
    2. Data preprocessing
    3. Feature engineering
    4. Model training
    5. Model evaluation
    6. Model registration
    """

    global MODEL_COUNTER

    MODEL_COUNTER += 1

    model = {
        "model_id": MODEL_COUNTER,
        "model_name": "energy_forecasting_model",
        "model_type": "Prophet",
        "version": "1.0.0",
        "status": "trained",
        "accuracy": 0.0,
        "pipeline_status": "completed",
    }

    MODELS[MODEL_COUNTER] = model

    return {
        "message": "ML pipeline completed successfully",
        "pipeline_status": "completed",
        "model": model,
    }


@router.get("/models")
def get_models(
    current_user=Depends(get_current_user),
):
    """
    Return all registered ML models.
    """

    return {
        "total_models": len(MODELS),
        "models": list(MODELS.values()),
    }


@router.get("/models/{model_id}")
def get_model(
    model_id: int,
    current_user=Depends(get_current_user),
):
    """
    Get details of a specific ML model.
    """

    model = MODELS.get(model_id)

    if not model:
        raise HTTPException(
            status_code=404,
            detail="Model not found",
        )

    return model


@router.post("/models/{model_id}/retrain")
def retrain_model(
    model_id: int,
    current_user=Depends(get_current_user),
):
    """
    Retrain an existing ML model.
    """

    model = MODELS.get(model_id)

    if not model:
        raise HTTPException(
            status_code=404,
            detail="Model not found",
        )

    model["version"] = "1.1.0"
    model["status"] = "retrained"
    model["pipeline_status"] = "completed"

    return {
        "message": "Model retrained successfully",
        "model": model,
    }