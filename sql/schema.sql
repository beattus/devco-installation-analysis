CREATE TABLE IF NOT EXISTS appliances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appliance_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS installation_estimates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appliance_id INTEGER NOT NULL,
    min_hours REAL NOT NULL,
    max_hours REAL NOT NULL,
    FOREIGN KEY (appliance_id) REFERENCES appliances(id)
);

CREATE TABLE IF NOT EXISTS project_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    technicians INTEGER NOT NULL,
    duration_weeks REAL NOT NULL,
    labor_cost REAL NOT NULL,
    projected_revenue REAL NOT NULL
);