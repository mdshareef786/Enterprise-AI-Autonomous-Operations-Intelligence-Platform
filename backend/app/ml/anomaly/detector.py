import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class AnomalyDetector:

    def __init__(
        self,
        contamination: float = 0.02,
    ):
        self.contamination = contamination

        self.scaler = StandardScaler()

        self.model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=42,
            n_jobs=-1,
        )

    @staticmethod
    def create_features(
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:

        data = dataframe.copy()

        data["timestamp"] = pd.to_datetime(
            data["timestamp"]
        )

        data["energy_kwh"] = pd.to_numeric(
            data["energy_kwh"],
            errors="coerce",
        )

        if "operational_load" not in data.columns:
            data["operational_load"] = 0

        if "temperature_c" not in data.columns:
            data["temperature_c"] = 0

        if "utilization_percent" not in data.columns:
            data["utilization_percent"] = 0

        data["hour"] = (
            data["timestamp"].dt.hour
        )

        data["day_of_week"] = (
            data["timestamp"].dt.dayofweek
        )

        data["rolling_mean_24"] = (
            data["energy_kwh"]
            .rolling(24, min_periods=1)
            .mean()
        )

        data["rolling_std_24"] = (
            data["energy_kwh"]
            .rolling(24, min_periods=1)
            .std()
            .fillna(0)
        )

        data["energy_deviation"] = (
            data["energy_kwh"]
            - data["rolling_mean_24"]
        )

        data["energy_zscore"] = np.where(
            data["rolling_std_24"] > 0,
            data["energy_deviation"]
            / data["rolling_std_24"],
            0,
        )

        return data

    def detect(
        self,
        dataframe: pd.DataFrame,
    ):

        data = self.create_features(
            dataframe
        )

        feature_columns = [
            "energy_kwh",
            "operational_load",
            "temperature_c",
            "utilization_percent",
            "energy_deviation",
            "energy_zscore",
        ]

        data = data.dropna(
            subset=feature_columns
        ).copy()

        if len(data) < 30:
            raise ValueError(
                "At least 30 records are required "
                "for anomaly detection."
            )

        X = data[feature_columns].astype(float)

        X_scaled = self.scaler.fit_transform(X)

        predictions = self.model.fit_predict(
            X_scaled
        )

        raw_scores = self.model.decision_function(
            X_scaled
        )

        data["is_anomaly"] = (
            predictions == -1
        )

        data["raw_score"] = raw_scores

        min_score = raw_scores.min()
        max_score = raw_scores.max()

        if max_score == min_score:
            data["anomaly_score"] = 0.0
        else:
            data["anomaly_score"] = (
                1
                - (
                    raw_scores - min_score
                )
                / (
                    max_score - min_score
                )
            )

        data["anomaly_score"] = (
            data["anomaly_score"]
            .clip(0, 1)
        )

        data["severity"] = data.apply(
            self._severity,
            axis=1,
        )

        data["anomaly_type"] = data.apply(
            self._classify_anomaly,
            axis=1,
        )

        return data

    @staticmethod
    def _severity(row):

        if not row["is_anomaly"]:
            return "normal"

        score = row["anomaly_score"]

        if score >= 0.85:
            return "critical"

        if score >= 0.65:
            return "high"

        if score >= 0.45:
            return "medium"

        return "low"

    @staticmethod
    def _classify_anomaly(row):

        if not row["is_anomaly"]:
            return "normal"

        zscore = abs(
            row["energy_zscore"]
        )

        if zscore >= 4:
            return "extreme_usage"

        if (
            row["temperature_c"] > 35
            and row["energy_kwh"]
            > row["rolling_mean_24"] * 1.25
        ):
            return "temperature_related"

        if (
            row["utilization_percent"] < 20
            and row["energy_kwh"]
            > row["rolling_mean_24"] * 1.25
        ):
            return "inefficient_usage"

        return "unusual_behavior"