from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.operational_record import OperationalRecord


def get_overall_analytics(
    db: Session,
    organization_id: int,
):
    total_consumption = db.scalar(
        select(
            func.coalesce(
                func.sum(OperationalRecord.energy_kwh),
                0,
            )
        ).where(
            OperationalRecord.organization_id == organization_id
        )
    )

    average_consumption = db.scalar(
        select(
            func.coalesce(
                func.avg(OperationalRecord.energy_kwh),
                0,
            )
        ).where(
            OperationalRecord.organization_id == organization_id
        )
    )

    maximum_consumption = db.scalar(
        select(
            func.coalesce(
                func.max(OperationalRecord.energy_kwh),
                0,
            )
        ).where(
            OperationalRecord.organization_id == organization_id
        )
    )

    minimum_consumption = db.scalar(
        select(
            func.coalesce(
                func.min(OperationalRecord.energy_kwh),
                0,
            )
        ).where(
            OperationalRecord.organization_id == organization_id
        )
    )

    total_records = db.scalar(
        select(
            func.count(OperationalRecord.id)
        ).where(
            OperationalRecord.organization_id == organization_id
        )
    )

    return {
        "total_records": total_records or 0,
        "total_consumption": round(
            float(total_consumption or 0),
            2,
        ),
        "average_consumption": round(
            float(average_consumption or 0),
            2,
        ),
        "maximum_consumption": round(
            float(maximum_consumption or 0),
            2,
        ),
        "minimum_consumption": round(
            float(minimum_consumption or 0),
            2,
        ),
    }