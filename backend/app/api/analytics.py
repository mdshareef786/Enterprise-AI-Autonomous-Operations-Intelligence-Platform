import pandas as pd

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_database
from app.core.dependencies import get_current_user

from app.models.operational_record import (
    OperationalRecord,
)

from app.models.user import User

from app.services.analytics_service import (
    AnalyticsService,
)


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


def get_organization_dataframe(
    current_user: User,
    db: Session,
):

    records = db.scalars(
        select(OperationalRecord)
        .where(
            OperationalRecord.organization_id
            == current_user.organization_id
        )
        .order_by(
            OperationalRecord.timestamp
        )
    ).all()

    if not records:

        raise HTTPException(
            status_code=404,
            detail=(
                "No operational data found "
                "for your organization."
            ),
        )

    return pd.DataFrame(
        [
            {
                "timestamp":
                    record.timestamp,

                "device_id":
                    record.device_id,

                "facility_id":
                    record.facility_id,

                "energy_kwh":
                    record.energy_kwh,

                "operational_load":
                    record.operational_load,

                "temperature_c":
                    record.temperature_c,

                "utilization_percent":
                    record.utilization_percent,
            }
            for record in records
        ]
    )


@router.get("/overview")
def analytics_overview(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):

    dataframe = get_organization_dataframe(
        current_user,
        db,
    )

    service = AnalyticsService()

    try:

        return service.analyze(
            dataframe
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

@router.get("/facility/{facility_id}")
def facility_analytics(
    facility_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):

    records = db.scalars(
        select(OperationalRecord)
        .where(
            OperationalRecord.organization_id
            == current_user.organization_id,

            OperationalRecord.facility_id
            == facility_id,
        )
        .order_by(
            OperationalRecord.timestamp
        )
    ).all()

    if not records:

        raise HTTPException(
            status_code=404,
            detail=(
                "No operational data found "
                "for this facility."
            ),
        )

    dataframe = pd.DataFrame(
        [
            {
                "timestamp": record.timestamp,
                "device_id": record.device_id,
                "facility_id": record.facility_id,
                "energy_kwh": record.energy_kwh,
                "operational_load":
                    record.operational_load,
                "temperature_c":
                    record.temperature_c,
                "utilization_percent":
                    record.utilization_percent,
            }
            for record in records
        ]
    )

    service = AnalyticsService()

    try:

        result = service.analyze(
            dataframe
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    result["facility_id"] = facility_id
    result["unique_devices"] = (
        dataframe["device_id"]
        .nunique()
    )

    return result


@router.get("/device/{device_id}")
def device_analytics(
    device_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):

    records = db.scalars(
        select(OperationalRecord)
        .where(
            OperationalRecord.organization_id
            == current_user.organization_id,

            OperationalRecord.device_id
            == device_id,
        )
        .order_by(
            OperationalRecord.timestamp
        )
    ).all()

    if not records:

        raise HTTPException(
            status_code=404,
            detail=(
                "No operational data found "
                "for this device."
            ),
        )

    dataframe = pd.DataFrame(
        [
            {
                "timestamp": record.timestamp,
                "device_id": record.device_id,
                "facility_id": record.facility_id,
                "energy_kwh": record.energy_kwh,
                "operational_load":
                    record.operational_load,
                "temperature_c":
                    record.temperature_c,
                "utilization_percent":
                    record.utilization_percent,
            }
            for record in records
        ]
    )

    service = AnalyticsService()

    try:

        result = service.analyze(
            dataframe
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    result["device_id"] = device_id

    result["facility_id"] = int(
        dataframe["facility_id"]
        .iloc[0]
    )

    return result

@router.get("/comparison")
def analytics_comparison(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):

    records = db.scalars(
        select(OperationalRecord)
        .where(
            OperationalRecord.organization_id
            == current_user.organization_id
        )
    ).all()

    if not records:

        raise HTTPException(
            status_code=404,
            detail=(
                "No operational data found."
            ),
        )

    dataframe = pd.DataFrame(
        [
            {
                "facility_id":
                    record.facility_id,

                "device_id":
                    record.device_id,

                "energy_kwh":
                    record.energy_kwh,

                "operational_load":
                    record.operational_load,

                "utilization_percent":
                    record.utilization_percent,
            }
            for record in records
        ]
    )

    facility_group = (
        dataframe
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
            device_count=(
                "device_id",
                "nunique",
            ),
        )
        .reset_index()
    )

    facility_comparison = []

    for row in facility_group.itertuples():

        facility_comparison.append(
            {
                "facility_id":
                    int(row.facility_id),

                "total_energy_kwh":
                    round(
                        float(
                            row.total_energy_kwh
                        ),
                        2,
                    ),

                "average_energy_kwh":
                    round(
                        float(
                            row.average_energy_kwh
                        ),
                        2,
                    ),

                "average_load":
                    round(
                        float(
                            row.average_load
                        ),
                        2,
                    ),

                "average_utilization_percent":
                    round(
                        float(
                            row.average_utilization_percent
                        ),
                        2,
                    ),

                "device_count":
                    int(row.device_count),
            }
        )

    facility_comparison.sort(
        key=lambda item:
            item["total_energy_kwh"],
        reverse=True,
    )

    device_group = (
        dataframe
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

    device_comparison = []

    for row in device_group.itertuples():

        device_comparison.append(
            {
                "device_id":
                    int(row.device_id),

                "total_energy_kwh":
                    round(
                        float(
                            row.total_energy_kwh
                        ),
                        2,
                    ),

                "average_energy_kwh":
                    round(
                        float(
                            row.average_energy_kwh
                        ),
                        2,
                    ),

                "average_load":
                    round(
                        float(
                            row.average_load
                        ),
                        2,
                    ),

                "average_utilization_percent":
                    round(
                        float(
                            row.average_utilization_percent
                        ),
                        2,
                    ),
            }
        )

    device_comparison.sort(
        key=lambda item:
            item["total_energy_kwh"],
        reverse=True,
    )

    return {
        "facilities": facility_comparison,
        "devices": device_comparison,
    }