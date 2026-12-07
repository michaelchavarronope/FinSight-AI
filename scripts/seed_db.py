"""
Seed the database with a demo company, admin user, and sample transactions.

Usage: python scripts/seed_db.py
Requires: PostgreSQL running, migrations applied.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database.session import async_session_factory
from app.models.company import Company
from app.models.user import User, UserRole
from app.services.import_service import process_import

SAMPLE_FILE = Path(__file__).resolve().parent.parent / "data" / "samples" / "sample_transactions.csv"
DEMO_PASSWORD_HASH = "$2b$12$9LcYIHbrv2/nMDhhGJ0HHOUtDMH.KqdMadtUKXpbm85iBTCjnG/sm"  # "demo1234"


async def seed():
    async with async_session_factory() as db:
        company = Company(
            name="TechSolutions SAS",
            tax_id="900123456-7",
            industry="Tecnologia",
            currency="COP",
        )
        db.add(company)
        await db.flush()

        admin = User(
            email="admin@techsolutions.com",
            password_hash=DEMO_PASSWORD_HASH,
            full_name="Admin Demo",
            company_id=company.id,
            role=UserRole.ADMIN,
        )
        db.add(admin)
        await db.flush()

        print(f"Company: {company.name} (id={company.id})")
        print(f"Admin:   {admin.email} / password: demo1234")

        if not SAMPLE_FILE.exists():
            print(f"ERROR: Sample file not found: {SAMPLE_FILE}")
            print("Run: python scripts/generate_sample_data.py")
            return

        file_content = SAMPLE_FILE.read_bytes()
        data_import, result = await process_import(
            db, company.id, file_content, "sample_transactions.csv"
        )
        await db.commit()

        print(f"\nImport result:")
        print(f"  Total rows:    {result.total_rows}")
        print(f"  Imported:      {result.imported_rows}")
        print(f"  Rejected:      {result.rejected_rows}")
        print(f"  Duplicates:    {result.duplicates_skipped}")
        if result.errors:
            print(f"  Errors: {len(result.errors)}")
            for e in result.errors[:5]:
                print(f"    Row {e.row}: [{e.column}] {e.reason}")

        print("\nSeed completed. Data is SYNTHETIC.")


if __name__ == "__main__":
    asyncio.run(seed())
