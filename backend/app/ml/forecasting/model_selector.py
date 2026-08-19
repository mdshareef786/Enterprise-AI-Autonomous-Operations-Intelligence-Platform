from app.ml.forecasting.evaluation import (
    evaluate_predictions,
)


def select_best_model(
    prophet_metrics: dict,
    xgboost_metrics: dict,
):
    candidates = [
        {
            "model": "Prophet",
            "mae": prophet_metrics["mae"],
            "rmse": prophet_metrics["rmse"],
        },
        {
            "model": "XGBoost",
            "mae": xgboost_metrics["mae"],
            "rmse": xgboost_metrics["rmse"],
        },
    ]

    best = min(
        candidates,
        key=lambda item: item["rmse"],
    )

    return {
        "selected_model": best["model"],
        "models": candidates,
    }