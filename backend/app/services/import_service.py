import io
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.models.data_import import DataImport, ImportStatus
from app.models.financial_category import CategoryType, FinancialCategory
from app.models.financial_transaction import FinancialTransaction, TransactionType

REQUIRED_COLUMNS = {"date", "type", "category", "amount"}
OPTIONAL_COLUMNS = {"description", "reference"}
VALID_TYPES = {"income", "expense"}


class ImportValidationError:
    def __init__(self, row: int, column: str, value: str, reason: str):
        self.row = row
        self.column = column
        self.value = value
        self.reason = reason

    def to_dict(self) -> dict:
        return {
            "row": self.row,
            "column": self.column,
            "value": str(self.value),
            "reason": self.reason,
        }


class ImportResult:
    def __init__(self):
        self.imported_rows: int = 0
        self.rejected_rows: int = 0
        self.total_rows: int = 0
        self.errors: list[ImportValidationError] = []
        self.warnings: list[str] = []
        self.duplicates_skipped: int = 0

    def to_dict(self) -> dict:
        return {
            "total_rows": self.total_rows,
            "imported_rows": self.imported_rows,
            "rejected_rows": self.rejected_rows,
            "duplicates_skipped": self.duplicates_skipped,
            "errors": [e.to_dict() for e in self.errors],
            "warnings": self.warnings,
        }


def _parse_date(value: str, row: int) -> tuple[date | None, ImportValidationError | None]:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date(), None
        except ValueError:
            continue
    return None, ImportValidationError(row, "date", str(value), "Formato de fecha no reconocido. Use YYYY-MM-DD")


def _parse_amount(value: str, row: int) -> tuple[Decimal | None, ImportValidationError | None]:
    try:
        clean = str(value).strip().replace(",", "").replace("$", "").replace(" ", "")
        amount = Decimal(clean)
        if amount <= 0:
            return None, ImportValidationError(row, "amount", str(value), "El monto debe ser mayor a cero")
        return amount, None
    except (InvalidOperation, ValueError):
        return None, ImportValidationError(row, "amount", str(value), "Valor numerico invalido")


def _validate_type(value: str, row: int) -> tuple[str | None, ImportValidationError | None]:
    clean = str(value).strip().lower()
    if clean in VALID_TYPES:
        return clean, None
    return None, ImportValidationError(
        row, "type", str(value), f"Tipo invalido. Use: {', '.join(VALID_TYPES)}"
    )


async def _get_or_create_category(
    db: AsyncSession, company_id: uuid.UUID, name: str, cat_type: str
) -> FinancialCategory:
    result = await db.execute(
        select(FinancialCategory).where(
            FinancialCategory.company_id == company_id,
            FinancialCategory.name == name.strip(),
        )
    )
    category = result.scalar_one_or_none()
    if category:
        return category

    category = FinancialCategory(
        company_id=company_id,
        name=name.strip(),
        type=CategoryType(cat_type),
    )
    db.add(category)
    await db.flush()
    return category


async def _check_duplicate(
    db: AsyncSession, company_id: uuid.UUID, tx_date: date, amount: Decimal, reference: str | None
) -> bool:
    if not reference:
        return False
    result = await db.execute(
        select(FinancialTransaction).where(
            FinancialTransaction.company_id == company_id,
            FinancialTransaction.date == tx_date,
            FinancialTransaction.amount == amount,
            FinancialTransaction.reference == reference,
        )
    )
    return result.scalar_one_or_none() is not None


def read_file(file_content: bytes, filename: str) -> pd.DataFrame:
    if filename.endswith(".csv"):
        for encoding in ("utf-8", "latin-1", "cp1252"):
            try:
                return pd.read_csv(io.BytesIO(file_content), encoding=encoding, dtype=str)
            except (UnicodeDecodeError, pd.errors.ParserError):
                continue
        raise ValueError("No se pudo decodificar el archivo CSV")

    if filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(file_content), dtype=str)

    raise ValueError("Formato no soportado. Use CSV (.csv) o Excel (.xlsx)")


def validate_columns(df: pd.DataFrame) -> list[str]:
    df.columns = [c.strip().lower() for c in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Columnas obligatorias faltantes: {', '.join(sorted(missing))}")

    extra = set(df.columns) - REQUIRED_COLUMNS - OPTIONAL_COLUMNS
    warnings = []
    if extra:
        warnings.append(f"Columnas ignoradas: {', '.join(sorted(extra))}")
    return warnings


async def process_import(
    db: AsyncSession,
    company_id: uuid.UUID,
    file_content: bytes,
    filename: str,
) -> tuple[DataImport, ImportResult]:
    result = ImportResult()

    data_import = DataImport(
        company_id=company_id,
        filename=filename,
        status=ImportStatus.PROCESSING,
    )
    db.add(data_import)
    await db.flush()

    try:
        df = read_file(file_content, filename)
    except ValueError as e:
        data_import.status = ImportStatus.FAILED
        data_import.error_log = {"fatal": str(e)}
        return data_import, result

    try:
        result.warnings = validate_columns(df)
    except ValueError as e:
        data_import.status = ImportStatus.FAILED
        data_import.error_log = {"fatal": str(e)}
        return data_import, result

    df = df.fillna("")
    result.total_rows = len(df)

    for idx, row in df.iterrows():
        row_num = int(idx) + 2  # +2: header + 0-indexed
        row_errors: list[ImportValidationError] = []

        parsed_date, err = _parse_date(row.get("date", ""), row_num)
        if err:
            row_errors.append(err)

        parsed_type, err = _validate_type(row.get("type", ""), row_num)
        if err:
            row_errors.append(err)

        parsed_amount, err = _parse_amount(row.get("amount", ""), row_num)
        if err:
            row_errors.append(err)

        category_name = str(row.get("category", "")).strip()
        if not category_name:
            row_errors.append(ImportValidationError(row_num, "category", "", "La categoria es obligatoria"))

        if row_errors:
            result.errors.extend(row_errors)
            result.rejected_rows += 1
            continue

        reference = str(row.get("reference", "")).strip() or None
        is_dup = await _check_duplicate(db, company_id, parsed_date, parsed_amount, reference)
        if is_dup:
            result.duplicates_skipped += 1
            continue

        category = await _get_or_create_category(db, company_id, category_name, parsed_type)

        transaction = FinancialTransaction(
            company_id=company_id,
            category_id=category.id,
            import_id=data_import.id,
            date=parsed_date,
            amount=parsed_amount,
            type=TransactionType(parsed_type),
            description=str(row.get("description", "")).strip() or None,
            reference=reference,
        )
        db.add(transaction)
        result.imported_rows += 1

    data_import.total_rows = result.total_rows
    data_import.imported_rows = result.imported_rows
    data_import.rejected_rows = result.rejected_rows
    data_import.error_log = result.to_dict() if result.errors else None
    data_import.status = ImportStatus.COMPLETED if result.imported_rows > 0 else ImportStatus.FAILED

    return data_import, result
