import pandas as pd

from app.ml.anomaly.detector import (
    AnomalyDetector,
)


class AnomalyService:

    def __init__(self):
        self.detector = AnomalyDetector()

    def prepare_dataframe(
        self,
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:

        dataframe = dataframe.copy()

        numeric_columns = [
            "energy_kwh",
            "operational_load",
            "temperature_c",
            "utilization_percent",
        ]

        for column in numeric_columns:
            if column not in dataframe.columns:
                dataframe[column] = 0.0

            dataframe[column] = pd.to_numeric(
                dataframe[column],
                errors="coerce",
            )

            dataframe[column] = (
                dataframe[column]
                .interpolate()
                .ffill()
                .bfill()
                .fillna(0)
            )

        return dataframe

    def analyze(
        self,
        dataframe: pd.DataFrame,
    ):

        dataframe = self.prepare_dataframe(
            dataframe
        )

        return self.detector.detect(
            dataframe
        )

    def summary(
        self,
        dataframe: pd.DataFrame,
    ):

        dataframe = self.prepare_dataframe(
            dataframe
        )

        result = self.detector.detect(
            dataframe
        )

        total = len(result)

        anomaly_count = int(
            result["is_anomaly"].sum()
        )

        severity_counts = (
            result[
                result["is_anomaly"]
            ]["severity"]
            .value_counts()
            .to_dict()
        )

        type_counts = (
            result[
                result["is_anomaly"]
            ]["anomaly_type"]
            .value_counts()
            .to_dict()
        )

        anomaly_rate = (
            anomaly_count / total * 100
            if total
            else 0
        )

        return {
            "total_records": total,
            "anomaly_count": anomaly_count,
            "anomaly_rate_percent": round(
                anomaly_rate,
                2,
            ),
            "severity_distribution":
                severity_counts,
            "anomaly_type_distribution":
                type_counts,
        }