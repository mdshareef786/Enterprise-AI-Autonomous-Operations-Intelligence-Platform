import pandas as pd


class AnalyticsService:

    def analyze(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        if dataframe.empty:
            raise ValueError(
                "No operational data available."
            )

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

        # ==========================================
        # Basic statistics
        # ==========================================

        total_energy = float(
            data["energy_kwh"].sum()
        )

        average_energy = float(
            data["energy_kwh"].mean()
        )

        maximum_energy = float(
            data["energy_kwh"].max()
        )

        minimum_energy = float(
            data["energy_kwh"].min()
        )

        # ==========================================
        # Operational metrics
        # ==========================================

        average_load = float(
            data["operational_load"].mean()
        )

        average_temperature = float(
            data["temperature_c"].mean()
        )

        average_utilization = float(
            data["utilization_percent"].mean()
        )

        maximum_load = float(
            data["operational_load"].max()
        )

        maximum_utilization = float(
            data["utilization_percent"].max()
        )

        # ==========================================
        # Entity counts
        # ==========================================

        unique_devices = (
            int(data["device_id"].nunique())
            if "device_id" in data.columns
            else 0
        )

        unique_facilities = (
            int(data["facility_id"].nunique())
            if "facility_id" in data.columns
            else 0
        )

        # ==========================================
        # Energy distribution
        # ==========================================

        energy_std = float(
            data["energy_kwh"].std()
        )

        if pd.isna(energy_std):
            energy_std = 0.0

        coefficient_of_variation = 0.0

        if average_energy > 0:
            coefficient_of_variation = (
                energy_std / average_energy
            ) * 100

        # ==========================================
        # Peak analysis
        # ==========================================

        peak_index = data[
            "energy_kwh"
        ].idxmax()

        peak_record = data.loc[
            peak_index
        ]

        peak_timestamp = None

        if "timestamp" in data.columns:

            peak_timestamp = (
                pd.to_datetime(
                    peak_record["timestamp"]
                ).isoformat()
            )

        # ==========================================
        # Energy by device
        # ==========================================

        device_breakdown = []

        if "device_id" in data.columns:

            grouped = (
                data
                .groupby("device_id")
                .agg(
                    total_energy_kwh=(
                        "energy_kwh",
                        "sum",
                    ),
                    average_energy_kwh=(
                        "energy_kwh",
                        "mean",
                    ),
                    average_load=(
                        "operational_load",
                        "mean",
                    ),
                    average_utilization_percent=(
                        "utilization_percent",
                        "mean",
                    ),
                )
                .reset_index()
            )

            grouped = grouped.sort_values(
                "total_energy_kwh",
                ascending=False,
            )

            for row in grouped.itertuples():

                device_breakdown.append(
                    {
                        "device_id": int(
                            row.device_id
                        ),
                        "total_energy_kwh": round(
                            float(
                                row.total_energy_kwh
                            ),
                            2,
                        ),
                        "average_energy_kwh": round(
                            float(
                                row.average_energy_kwh
                            ),
                            2,
                        ),
                        "average_load": round(
                            float(
                                row.average_load
                            ),
                            2,
                        ),
                        "average_utilization_percent": round(
                            float(
                                row.average_utilization_percent
                            ),
                            2,
                        ),
                    }
                )

        # ==========================================
        # Energy by facility
        # ==========================================

        facility_breakdown = []

        if "facility_id" in data.columns:

            grouped = (
                data
                .groupby("facility_id")
                .agg(
                    total_energy_kwh=(
                        "energy_kwh",
                        "sum",
                    ),
                    average_energy_kwh=(
                        "energy_kwh",
                        "mean",
                    ),
                    average_load=(
                        "operational_load",
                        "mean",
                    ),
                    average_utilization_percent=(
                        "utilization_percent",
                        "mean",
                    ),
                )
                .reset_index()
            )

            grouped = grouped.sort_values(
                "total_energy_kwh",
                ascending=False,
            )

            for row in grouped.itertuples():

                facility_breakdown.append(
                    {
                        "facility_id": int(
                            row.facility_id
                        ),
                        "total_energy_kwh": round(
                            float(
                                row.total_energy_kwh
                            ),
                            2,
                        ),
                        "average_energy_kwh": round(
                            float(
                                row.average_energy_kwh
                            ),
                            2,
                        ),
                        "average_load": round(
                            float(
                                row.average_load
                            ),
                            2,
                        ),
                        "average_utilization_percent": round(
                            float(
                                row.average_utilization_percent
                            ),
                            2,
                        ),
                    }
                )

        # ==========================================
        # Overall analytics response
        # ==========================================

        return {
            "total_records": int(
                len(data)
            ),

            "total_energy_kwh": round(
                total_energy,
                2,
            ),

            "average_energy_kwh": round(
                average_energy,
                2,
            ),

            "maximum_energy_kwh": round(
                maximum_energy,
                2,
            ),

            "minimum_energy_kwh": round(
                minimum_energy,
                2,
            ),

            "average_operational_load": round(
                average_load,
                2,
            ),

            "maximum_operational_load": round(
                maximum_load,
                2,
            ),

            "average_temperature_c": round(
                average_temperature,
                2,
            ),

            "average_utilization_percent": round(
                average_utilization,
                2,
            ),

            "maximum_utilization_percent": round(
                maximum_utilization,
                2,
            ),

            "energy_standard_deviation": round(
                energy_std,
                2,
            ),

            "energy_variation_percent": round(
                coefficient_of_variation,
                2,
            ),

            "unique_devices": unique_devices,

            "unique_facilities": unique_facilities,

            "peak": {
                "energy_kwh": round(
                    float(
                        peak_record[
                            "energy_kwh"
                        ]
                    ),
                    2,
                ),
                "timestamp": peak_timestamp,
                "device_id": (
                    int(
                        peak_record[
                            "device_id"
                        ]
                    )
                    if "device_id"
                    in peak_record
                    else None
                ),
                "facility_id": (
                    int(
                        peak_record[
                            "facility_id"
                        ]
                    )
                    if "facility_id"
                    in peak_record
                    else None
                ),
            },

            "device_breakdown":
                device_breakdown,

            "facility_breakdown":
                facility_breakdown,
        }