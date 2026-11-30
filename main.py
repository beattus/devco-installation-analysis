
import pandas as pd

# 1. Project information
apartments = 272
technicians_list = [4, 20, 50]

hours_per_week = 40
productivity_rate = 0.80
hourly_cost = 30

# 2. Appliance pricing
data = {
    "appliance": [
        "Dishwasher",
        "OTR Microwave",
        "Slide-in Range",
        "Refrigerator",
        "Stacked Washer & Dryer"
    ],
    "quantity": [272, 272, 272, 272, 272],
    "price": [80, 70, 35, 15, 115],
    "min_hours": [1, 1, 0.5, 0.75, 1.5],
    "max_hours": [1.5, 1.5, 0.75, 1.25, 2]
}

df = pd.DataFrame(data)

# 3. Calculate revenue
df["revenue"] = df["quantity"] * df["price"]

# 4. Calculate labor hours
df["min_labor_hours"] = df["quantity"] * df["min_hours"]
df["max_labor_hours"] = df["quantity"] * df["max_hours"]

total_revenue = df["revenue"].sum()
min_hours = df["min_labor_hours"].sum()
max_hours = df["max_labor_hours"].sum()

average_hours = (min_hours + max_hours) / 2

# 5. Compare staffing scenarios
results = []

for technicians in technicians_list:

    weekly_capacity = (
        technicians * hours_per_week * productivity_rate
    )

    project_duration = average_hours / weekly_capacity

    paid_hours = project_duration * technicians * hours_per_week

    labor_cost = paid_hours * hourly_cost

    remaining_revenue = total_revenue - labor_cost

    results.append({
        "technicians": technicians,
        "duration_weeks": round(project_duration, 2),
        "labor_cost": round(labor_cost, 2),
        "revenue": total_revenue,
        "remaining_revenue": round(remaining_revenue, 2)
    })

results_df = pd.DataFrame(results)

# 6. Display results
print("\nPROJECT REVENUE")
print(df[["appliance", "quantity", "revenue"]])

print("\nOPERATIONAL SCENARIOS")
print(results_df)

print("\nTOTAL PROJECT REVENUE:", total_revenue)
print("MINIMUM LABOR HOURS:", min_hours)
print("MAXIMUM LABOR HOURS:", max_hours)



import matplotlib.pyplot as plt

# GRAPH 1 - Revenue by appliance

plt.figure(figsize=(10, 5))

plt.bar(df["appliance"], df["revenue"])

plt.title("DevCo - Revenue by Appliance")
plt.xlabel("Appliance")
plt.ylabel("Revenue (USD)")
plt.xticks(rotation=25, ha="right")

plt.tight_layout()
plt.savefig("revenue_by_appliance.png")
plt.show()


# GRAPH 2 - Operational scenarios

plt.figure(figsize=(8, 5))

plt.bar(
    results_df["technicians"].astype(str),
    results_df["duration_weeks"]
)

plt.title("Project Duration by Team Size")
plt.xlabel("Number of Technicians")
plt.ylabel("Duration (Weeks)")

plt.tight_layout()
plt.savefig("project_duration.png")
plt.show()


# GRAPH 3 - Revenue vs Labor Cost

plt.figure(figsize=(8, 5))

plt.bar(
    results_df["technicians"].astype(str),
    results_df["labor_cost"],
    label="Labor Cost"
)

plt.axhline(
    y=total_revenue,
    linestyle="--",
    label="Projected Revenue"
)

plt.title("Revenue vs Labor Cost")
plt.xlabel("Number of Technicians")
plt.ylabel("Amount (USD)")
plt.legend()

plt.tight_layout()
plt.savefig("financial_comparison.png")
plt.show()


import sqlite3
from pathlib import Path

# Localização dos arquivos
project_dir = Path(__file__).resolve().parent
schema_path = project_dir / "sql" / "schema.sql"
database_path = project_dir / "devco_project.db"

# Conectar ao banco
with sqlite3.connect(database_path) as conn:

    conn.execute("PRAGMA foreign_keys = ON")

    # Criar as tabelas usando o schema.sql
    with open(schema_path, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    # Limpar dados anteriores para evitar duplicações
    conn.execute("DELETE FROM installation_estimates")
    conn.execute("DELETE FROM project_scenarios")
    conn.execute("DELETE FROM appliances")

    # Inserir eletrodomésticos e estimativas
    for row in df.itertuples(index=False):

        cursor = conn.execute("""
            INSERT INTO appliances
            (appliance_name, quantity, unit_price)
            VALUES (?, ?, ?)
        """, (row.appliance, row.quantity, row.price))

        appliance_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO installation_estimates
            (appliance_id, min_hours, max_hours)
            VALUES (?, ?, ?)
        """, (appliance_id, row.min_hours, row.max_hours))

    # Inserir cenários operacionais
    for row in results_df.itertuples(index=False):

        conn.execute("""
            INSERT INTO project_scenarios
            (technicians, duration_weeks, labor_cost, projected_revenue)
            VALUES (?, ?, ?, ?)
        """, (
            row.technicians,
            row.duration_weeks,
            row.labor_cost,
            row.revenue
        ))

print("Database created and data inserted successfully!")

import sqlite3
from pathlib import Path

database_path = Path(__file__).resolve().parent / "devco_project.db"

with sqlite3.connect(database_path) as conn:

    print("\nAPPLIANCES TABLE:")
    result = conn.execute("""
        SELECT appliance_name, quantity, unit_price
        FROM appliances
    """)

    for row in result:
        print(row)

    print("\nPROJECT SCENARIOS:")
    result = conn.execute("""
        SELECT technicians, duration_weeks, labor_cost
        FROM project_scenarios
    """)

    for row in result:
        print(row)
with sqlite3.connect(database_path) as conn:

    query = """
        SELECT
            appliance_name,
            quantity * unit_price AS total_revenue
        FROM appliances
        ORDER BY total_revenue DESC;
    """

    result = conn.execute(query)

    print("\nREVENUE BY APPLIANCE:")

    for row in result:
        print(row)        

with sqlite3.connect(database_path) as conn:

    query = """
        SELECT
            appliance_name,
            quantity * unit_price AS revenue,
            ROUND(
                (quantity * unit_price * 100.0) /
                (SELECT SUM(quantity * unit_price) FROM appliances),
                2
            ) AS revenue_percentage
        FROM appliances
        ORDER BY revenue DESC;
    """

    result = conn.execute(query)

    print("\nREVENUE CONTRIBUTION:")

    for row in result:
        print(f"{row[0]}: ${row[1]:,.2f} ({row[2]}%)")

with sqlite3.connect(database_path) as conn:

    query = """
        SELECT
            technicians,
            duration_weeks,
            labor_cost,
            projected_revenue - labor_cost AS revenue_after_labor
        FROM project_scenarios
        ORDER BY duration_weeks ASC;
    """

    result = conn.execute(query)

    print("\nOPERATIONAL ANALYSIS:")

    for row in result:
        print(
            f"Technicians: {row[0]} | "
            f"Duration: {row[1]} weeks | "
            f"Labor cost: ${row[2]:,.2f} | "
            f"Revenue after labor: ${row[3]:,.2f}"
        )

# Create a folder for exported data
output_dir = Path(__file__).resolve().parent / "data"
output_dir.mkdir(exist_ok=True)

# Export appliance revenue data
df.to_csv(
    output_dir / "appliance_revenue.csv",
    index=False
)

# Export operational scenarios
results_df.to_csv(
    output_dir / "operational_scenarios.csv",
    index=False
)

print("\nCSV files exported successfully!")
        
        
        