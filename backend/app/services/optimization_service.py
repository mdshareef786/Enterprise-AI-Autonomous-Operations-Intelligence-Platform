import pandas as pd

from app.ml.forecasting.forecast_service import (
    generate_forecast,
)

from app.ml.optimization.engine import (
    OptimizationEngine,
)
from app.ml.optimization.risk_engine import (
    ForecastRiskEngine,
)

class OptimizationService:

    def __init__(self):
        self.engine = OptimizationEngine()

    def optimize(
        self,
        dataframe: pd.DataFrame,
        db,
        organization_id: int,
        device_id: int,
        forecast_horizon: int = 24,
    ):

        data = dataframe.copy()

        numeric_columns = [
            "energy_kwh",
            "operational_load",
            "temperature_c",
            "utilization_percent",
        ]

        for column in numeric_columns:

            if column not in data.columns:
                data[column] = 0.0

            data[column] = pd.to_numeric(
                data[column],
                errors="coerce",
            )

            data[column] = (
                data[column]
                .interpolate()
                .ffill()
                .bfill()
                .fillna(0)
            )

        latest = data.iloc[-1]

        current_energy = float(
            latest["energy_kwh"]
        )

        operational_load = float(
            latest["operational_load"]
        )

        utilization_percent = float(
            latest["utilization_percent"]
        )

        temperature_c = float(
            latest["temperature_c"]
        )

        # ==========================================
        # Generate actual ML forecast
        # ==========================================

        forecast_result = generate_forecast(
            db=db,
            organization_id=organization_id,
            device_id=device_id,
            horizon_hours=forecast_horizon,
        )

        forecast_points = (
            forecast_result["forecast"]
        )

        if not forecast_points:
            raise ValueError(
                "Forecast generation returned no data."
            )

        # ==========================================
        # Forecast statistics
        # ==========================================

        predicted_values = [
            point["predicted_value"]
            for point in forecast_points
        ]

        peak_forecast = max(
            predicted_values
        )

        average_forecast = sum(
            predicted_values
        ) / len(predicted_values)

        peak_index = predicted_values.index(
            peak_forecast
        )

        peak_time = forecast_points[
            peak_index
        ]["timestamp"]

        forecast_increase_percent = 0.0

        if current_energy > 0:

            forecast_increase_percent = (
                (
                    peak_forecast
                    - current_energy
                )
                / current_energy
            ) * 100

        # ==========================================
        # Optimization
        # ==========================================

        optimization_result = (
            self.engine.optimize(
                current_energy=current_energy,

                forecast_energy=peak_forecast,

                operational_load=
                    operational_load,

                utilization_percent=
                    utilization_percent,

                temperature_c=
                    temperature_c,
            )
        )


        # ==========================================
        # Forecast risk analysis
        # ==========================================

        risk_engine = ForecastRiskEngine()

        forecast_risk = risk_engine.classify(
            current_energy=current_energy,
            peak_energy=peak_forecast,
            upper_bound=max(
                point["upper_bound"]
                for point in forecast_points
            ),
        )

        optimization_result[
            "forecast_risk"
        ] = forecast_risk

        # ==========================================
        # Return combined intelligence
        # ==========================================

        optimization_result[
            "forecast"
        ] = {
            "model":
                forecast_result["model"],

            "horizon_hours":
                forecast_horizon,

            "forecast_points":
                len(forecast_points),

            "average_predicted_energy_kwh":
                round(
                    average_forecast,
                    2,
                ),

            "peak_predicted_energy_kwh":
                round(
                    peak_forecast,
                    2,
                ),

            "peak_time":
                peak_time,

            "forecast_increase_percent":
                round(
                    forecast_increase_percent,
                    2,
                ),

            "lower_bound":
                round(
                    min(
                        point["lower_bound"]
                        for point
                        in forecast_points
                    ),
                    2,
                ),

            "upper_bound":
                round(
                    max(
                        point["upper_bound"]
                        for point
                        in forecast_points
                    ),
                    2,
                ),
        }

        optimization_result[
            "current_conditions"
        ] = {
            "current_energy_kwh":
                round(
                    current_energy,
                    2,
                ),

            "operational_load":
                round(
                    operational_load,
                    2,
                ),

            "utilization_percent":
                round(
                    utilization_percent,
                    2,
                ),

            "temperature_c":
                round(
                    temperature_c,
                    2,
                ),
        }

        return optimization_result