from dataclasses import dataclass


@dataclass
class OptimizationStrategy:

    name: str
    description: str

    estimated_savings_percent: float

    operational_impact_percent: float

    implementation_cost: float

    risk_percent: float

    applicability_score: float


class OptimizationEngine:

    def generate_strategies(
        self,
        current_energy: float,
        forecast_energy: float,
        operational_load: float,
        utilization_percent: float,
        temperature_c: float,
    ):

        strategies = []

        # ==========================================
        # 1. Load Redistribution
        # ==========================================

        load_pressure = min(
            operational_load / 100,
            1,
        )

        strategies.append(
            OptimizationStrategy(
                name="load_redistribution",
                description=(
                    "Redistribute workload from "
                    "high-load devices to available "
                    "lower-load devices."
                ),
                estimated_savings_percent=12.0,
                operational_impact_percent=4.0,
                implementation_cost=20.0,
                risk_percent=8.0,
                applicability_score=load_pressure,
            )
        )

        # ==========================================
        # 2. Dynamic Scheduling
        # ==========================================

        utilization_pressure = min(
            utilization_percent / 100,
            1,
        )

        strategies.append(
            OptimizationStrategy(
                name="dynamic_scheduling",
                description=(
                    "Move non-critical workloads "
                    "to lower-demand operating periods."
                ),
                estimated_savings_percent=15.0,
                operational_impact_percent=6.0,
                implementation_cost=15.0,
                risk_percent=10.0,
                applicability_score=
                    utilization_pressure,
            )
        )

        # ==========================================
        # 3. Cooling Optimization
        # ==========================================

        temperature_pressure = min(
            max(
                (temperature_c - 20) / 20,
                0,
            ),
            1,
        )

        strategies.append(
            OptimizationStrategy(
                name="cooling_optimization",
                description=(
                    "Optimize cooling operation "
                    "during high-temperature periods "
                    "while maintaining required "
                    "operational limits."
                ),
                estimated_savings_percent=18.0,
                operational_impact_percent=5.0,
                implementation_cost=10.0,
                risk_percent=7.0,
                applicability_score=
                    temperature_pressure,
            )
        )

        # ==========================================
        # 4. Capacity Management
        # ==========================================

        forecast_pressure = 0

        if current_energy > 0:

            forecast_pressure = min(
                max(
                    (
                        forecast_energy
                        / current_energy
                    ) - 1,
                    0,
                ),
                1,
            )

        strategies.append(
            OptimizationStrategy(
                name="capacity_management",
                description=(
                    "Prepare additional capacity "
                    "and redistribute future demand "
                    "before predicted peak usage."
                ),
                estimated_savings_percent=10.0,
                operational_impact_percent=3.0,
                implementation_cost=30.0,
                risk_percent=5.0,
                applicability_score=
                    forecast_pressure,
            )
        )

        # ==========================================
        # 5. Predictive Shutdown
        # ==========================================

        shutdown_pressure = max(
            load_pressure
            * utilization_pressure,
            0,
        )

        strategies.append(
            OptimizationStrategy(
                name="predictive_shutdown",
                description=(
                    "Temporarily reduce or shut down "
                    "non-critical devices during "
                    "predicted high-load periods."
                ),
                estimated_savings_percent=22.0,
                operational_impact_percent=10.0,
                implementation_cost=5.0,
                risk_percent=18.0,
                applicability_score=
                    shutdown_pressure,
            )
        )

        return strategies

    @staticmethod
    def score_strategy(
        strategy: OptimizationStrategy,
    ):

        # ------------------------------------------
        # Base score
        # ------------------------------------------

        score = (
            strategy.estimated_savings_percent
            * 0.40

            + strategy.operational_impact_percent
            * 0.10

            - strategy.implementation_cost
            * 0.10

            - strategy.risk_percent
            * 0.15

            + strategy.applicability_score
            * 10
        )

        return round(
            score,
            4,
        )

    def optimize(
        self,
        current_energy: float,
        forecast_energy: float,
        operational_load: float,
        utilization_percent: float,
        temperature_c: float,
    ):

        strategies = self.generate_strategies(
            current_energy=current_energy,
            forecast_energy=forecast_energy,
            operational_load=operational_load,
            utilization_percent=utilization_percent,
            temperature_c=temperature_c,
        )

        ranking = []

        for strategy in strategies:

            score = self.score_strategy(
                strategy
            )

            expected_savings = (
                current_energy
                * strategy.estimated_savings_percent
                / 100
            )

            ranking.append(
                {
                    "strategy":
                        strategy.name,

                    "description":
                        strategy.description,

                    "score":
                        score,

                    "estimated_savings_percent":
                        strategy.estimated_savings_percent,

                    "estimated_energy_savings_kwh":
                        round(
                            expected_savings,
                            2,
                        ),

                    "operational_impact_percent":
                        strategy.operational_impact_percent,

                    "implementation_cost":
                        strategy.implementation_cost,

                    "risk_percent":
                        strategy.risk_percent,

                    "applicability_score":
                        round(
                            strategy
                            .applicability_score,
                            4,
                        ),
                }
            )

        ranking.sort(
            key=lambda item:
                item["score"],
            reverse=True,
        )

        best = ranking[0]

        confidence = (
            0.50
            + (
                best["applicability_score"]
                * 0.40
            )
        )

        confidence = min(
            confidence,
            0.95,
        )

        return {
            "recommended_strategy":
                best["strategy"],

            "recommendation":
                best["description"],

            "ranking":
                ranking,

            "expected_savings_percent":
                best[
                    "estimated_savings_percent"
                ],

            "expected_energy_savings_kwh":
                best[
                    "estimated_energy_savings_kwh"
                ],

            "confidence":
                round(
                    confidence,
                    4,
                ),
        }