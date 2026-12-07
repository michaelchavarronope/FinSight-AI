from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.data_import import DataImport
from app.models.user import User
from app.schemas.imports import ImportListItem, ImportResponse
from app.services.import_service import process_import

router = APIRouter(prefix="/imports", tags=["imports"])

TEMPLATE_PATH = Path(__file__).resolve().parents[4] / "data" / "templates" / "import_template.csv"


@router.post("/upload", response_model=ImportResponse)
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    data_import, result = await process_import(db, current_user.company_id, content, file.filename)

    return ImportResponse(
        import_id=data_import.id,
        filename=data_import.filename,
        status=data_import.status.value,
        total_rows=result.total_rows,
        imported_rows=result.imported_rows,
        rejected_rows=result.rejected_rows,
        duplicates_skipped=result.duplicates_skipped,
        errors=[e.to_dict() for e in result.errors],
        warnings=result.warnings,
    )


@router.get("/history", response_model=list[ImportListItem])
async def import_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(DataImport)
        .where(DataImport.company_id == current_user.company_id)
        .order_by(DataImport.created_at.desc())
    )
    return result.scalars().all()


@router.get("/template")
async def download_template():
    return FileResponse(
        path=str(TEMPLATE_PATH),
        media_type="text/csv",
        filename="plantilla_importacion.csv",
    )
