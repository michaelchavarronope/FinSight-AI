"""
Generate synthetic financial data for FinSight AI demo.

Creates 24 months of transactions for a fictional company "TechSolutions SAS"
with realistic patterns: seasonality, growth trends, and controlled anomalies.

ALL DATA IS SYNTHETIC - clearly identified as such.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = date(2024, 1, 1)
END_DATE = date(2025, 12, 31)

INCOME_CATEGORIES = [
    ("Ventas de software", 5_000_000, 12_000_000),
    ("Consultorias", 2_000_000, 6_000_000),
    ("Soporte tecnico", 1_000_000, 3_000_000),
    ("Capacitaciones", 500_000, 2_000_000),
]

EXPENSE_CATEGORIES = [
    ("Nomina", 4_000_000, 5_500_000),
    ("Arriendo oficina", 2_800_000, 2_800_000),
    ("Servicios publicos", 350_000, 600_000),
    ("Internet y comunicaciones", 250_000, 350_000),
    ("Licencias de software", 400_000, 800_000),
    ("Marketing digital", 300_000, 1_200_000),
    ("Suministros oficina", 100_000, 300_000),
    ("Transporte", 150_000, 400_000),
    ("Impuestos", 500_000, 1_500_000),
    ("Seguros", 200_000, 400_000),
    ("Mantenimiento equipos", 100_000, 500_000),
    ("Capacitacion empleados", 200_000, 600_000),
]

SEASONALITY = {
    1: 0.85, 2: 0.90, 3: 1.00, 4: 1.05, 5: 1.00, 6: 0.95,
    7: 0.80, 8: 0.85, 9: 1.10, 10: 1.15, 11: 1.20, 12: 0.90,
}

ANOMALY_MONTHS = [(2024, 4, "expense"), (2024, 8, "income"), (2025, 3, "expense"), (2025, 10, "income")]


def generate_transactions():
    transactions = []
    ref_counter = {"income": 0, "expense": 0}

    current = START_DATE
    while current <= END_DATE:
        month = current.month
        year = current.year
        season_factor = SEASONALITY[month]
        growth_factor = 1.0 + (year - 2024) * 0.08

        is_anomaly_month = any(y == year and m == month for y, m, _ in ANOMALY_MONTHS)
        anomaly_type = next((t for y, m, t in ANOMALY_MONTHS if y == year and m == month), None)

        for cat_name, min_val, max_val in INCOME_CATEGORIES:
            num_transactions = random.randint(2, 5)
            for _ in range(num_transactions):
                day = random.randint(1, 28)
                tx_date = date(year, month, day)
                base = random.uniform(min_val, max_val) / 4
                amount = round(base * season_factor * growth_factor, 2)

                if is_anomaly_month and anomaly_type == "income" and random.random() < 0.15:
                    amount = round(amount * random.uniform(3.0, 5.0), 2)

                ref_counter["income"] += 1
                transactions.append({
                    "date": tx_date.isoformat(),
                    "type": "income",
                    "category": cat_name,
                    "amount": amount,
                    "description": f"{cat_name} - {tx_date.strftime('%B %Y')}",
                    "reference": f"ING-{ref_counter['income']:04d}",
                })

        for cat_name, min_val, max_val in EXPENSE_CATEGORIES:
            if cat_name == "Arriendo oficina":
                tx_date = date(year, month, 1)
                ref_counter["expense"] += 1
                transactions.append({
                    "date": tx_date.isoformat(),
                    "type": "expense",
                    "category": cat_name,
                    "amount": min_val,
                    "description": f"Arriendo mensual - {tx_date.strftime('%B %Y')}",
                    "reference": f"GAS-{ref_counter['expense']:04d}",
                })
                continue

            if cat_name == "Nomina":
                for quinc in [15, 28]:
                    tx_date = date(year, month, min(quinc, 28))
                    amount = round(random.uniform(min_val, max_val) / 2, 2)
                    ref_counter["expense"] += 1
                    transactions.append({
                        "date": tx_date.isoformat(),
                        "type": "expense",
                        "category": cat_name,
                        "amount": amount,
                        "description": f"Nomina quincenal - {tx_date.strftime('%B %Y')}",
                        "reference": f"GAS-{ref_counter['expense']:04d}",
                    })
                continue

            num_transactions = random.randint(1, 3)
            for _ in range(num_transactions):
                day = random.randint(1, 28)
                tx_date = date(year, month, day)
                amount = round(random.uniform(min_val, max_val) / 2, 2)

                if is_anomaly_month and anomaly_type == "expense" and random.random() < 0.12:
                    amount = round(amount * random.uniform(3.5, 6.0), 2)

                ref_counter["expense"] += 1
                transactions.append({
                    "date": tx_date.isoformat(),
                    "type": "expense",
                    "category": cat_name,
                    "amount": amount,
                    "description": f"{cat_name} - {tx_date.strftime('%B %Y')}",
                    "reference": f"GAS-{ref_counter['expense']:04d}",
                })

        next_month = month + 1
        next_year = year
        if next_month > 12:
            next_month = 1
            next_year += 1
        current = date(next_year, next_month, 1)

    transactions.sort(key=lambda t: t["date"])
    return transactions


def main():
    transactions = generate_transactions()

    output_file = OUTPUT_DIR / "sample_transactions.csv"
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "type", "category", "amount", "description", "reference"])
        writer.writeheader()
        writer.writerows(transactions)

    total_income = sum(t["amount"] for t in transactions if t["type"] == "income")
    total_expense = sum(t["amount"] for t in transactions if t["type"] == "expense")
    months = len({t["date"][:7] for t in transactions})
    categories = len({t["category"] for t in transactions})

    print(f"Generated {len(transactions)} transactions")
    print(f"  Period: {transactions[0]['date']} to {transactions[-1]['date']} ({months} months)")
    print(f"  Categories: {categories}")
    print(f"  Total income:  ${total_income:,.2f} COP")
    print(f"  Total expense: ${total_expense:,.2f} COP")
    print(f"  Net:           ${total_income - total_expense:,.2f} COP")
    print(f"  Output: {output_file}")
    print("\nNOTE: All data is SYNTHETIC, generated for demo purposes.")


if __name__ == "__main__":
    main()
