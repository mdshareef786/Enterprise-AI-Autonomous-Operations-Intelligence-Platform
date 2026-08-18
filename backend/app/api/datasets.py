import pandas as pd

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    get_database,
)
from app.models.dataset import Dataset
from app.models.device import Device
from app.models.facility import Facility
from app.models.operational_record import OperationalRecord
from app.models.user import User
from app.schemas.dataset import DatasetResponse
from app.services.dataset_service import (
    validate_dataset,
)


router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"],
)


@router.post(
    "/upload",
    response_model=DatasetResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_dataset(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database),
):
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are supported",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    dataframe, validation_errors = validate_dataset(
        content
    )

    dataset = Dataset(
        organization_id=current_user.organization_id,
        name=file.filename.rsplit(".", 1)[0],
        original_filename=file.filename,
        status="processing",
    )

    db.add(dataset)
    db.flush()

    dataset.total_rows = len(dataframe)

    if validation_errors and dataframe.empty:
        dataset.status = "failed"
        dataset.invalid_rows = 0
        dataset.quality_score = 0.0
        dataset.error_message = "; ".join(
            validation_errors
        )

        db.commit()
        db.refresh(dataset)

        return dataset

    valid_rows = 0
    invalid_rows = 0

    for row in dataframe.to_dict("records"):

        facility = db.scalar(
            select(Facility).where(
                Facility.id == int(row["facility_id"]),
                Facility.organization_id
                == current_user.organization_id,
            )
        )

        if not facility:
            invalid_rows += 1
            continue

        device = db.scalar(
            select(Device)
            .join(Facility)
            .where(
                Device.id == int(row["device_id"]),
                Facility.organization_id
                == current_user.organization_id,
                Device.facility_id
                == int(row["facility_id"]),
            )
        )

        if not device:
            invalid_rows += 1
            continue

        record = OperationalRecord(
            dataset_id=dataset.id,
            organization_id=current_user.organization_id,
            facility_id=int(row["facility_id"]),
            device_id=int(row["device_id"]),
            timestamp=row["timestamp"].to_pydatetime(),
            energy_kwh=float(row["energy_kwh"]),
            operational_load=(
                float(row["operational_load"])
                if "operational_load" in row
                and row["operational_load"] is not None
                and not isinstance(
                    row["operational_load"],
                    float,
                ) or (
                    "operational_load" in row
                    and pd.notna(row["operational_load"])
                )
                else None
            ),
            temperature_c=(
                float(row["temperature_c"])
                if "temperature_c" in row
                and pd.notna(row["temperature_c"])
                else None
            ),
            utilization_percent=(
                float(row["utilization_percent"])
                if "utilization_percent" in row
                and pd.notna(row["utilization_percent"])
                else None
            ),
        )

        db.add(record)
        valid_rows += 1

    dataset.valid_rows = valid_rows
    dataset.invalid_rows = invalid_rows

    if dataset.total_rows > 0:
        dataset.quality_score = round(
            (valid_rows / dataset.total_rows) * 100,
            2,
        )

    if valid_rows == 0:
        dataset.status = "failed"
    elif invalid_rows > 0 or validation_errors:
        dataset.status = "completed_with_warnings"
        dataset.error_message = "; ".join(
            validation_errors
        )
    else:
        dataset.status = "completed"

    db.commit()
    db.refresh(dataset)

    return dataset


@router.get(
    "",
    response_model=list[DatasetResponse],
)
def list_datasets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database),
):
    datasets = db.scalars(
        select(Dataset)
        .where(
            Dataset.organization_id
            == current_user.organization_id
        )
        .order_by(Dataset.id.desc())
    ).all()

    return datasets

@router.delete(
    "/{dataset_id}",
)
def delete_dataset(
    dataset_id: int,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(
        get_database
    ),
):
    dataset = db.scalar(
        select(Dataset).where(
            Dataset.id == dataset_id,
            Dataset.organization_id
            == current_user.organization_id,
        )
    )

    if not dataset:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found",
        )

    db.delete(dataset)
    db.commit()

    return {
        "message": "Dataset deleted successfully",
        "dataset_id": dataset_id,
    }