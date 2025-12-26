# Metabase Setup Guide

This guide explains how to set up Metabase to visualize data from the DuckDB warehouse.

## Prerequisites

- Docker and Docker Compose installed
- The DuckDB warehouse file created (`data/warehouse.duckdb`)

## Quick Start

1. Ensure you've run the pipeline to create the warehouse:
   ```bash
   make orchestrate
   ```

2. Start Metabase:
   ```bash
   docker compose -f visualization/docker-compose.metabase.yml up -d
   ```

3. Open Metabase in your browser:
   - URL: http://localhost:3000
   - Initial setup will prompt you to create an admin account

## Connecting to DuckDB

Metabase doesn't have native DuckDB support, but you can use one of these approaches:

### Option 1: Use DuckDB JDBC Driver (Recommended)

1. Download the DuckDB JDBC driver:
   ```bash
   mkdir -p visualization/metabase-drivers
   cd visualization/metabase-drivers
   wget https://github.com/duckdb/duckdb/releases/download/v0.10.0/duckdb_jdbc-0.10.0.jar
   ```

2. Mount the driver in docker-compose.metabase.yml (uncomment the volumes section)

3. Restart Metabase:
   ```bash
   docker compose -f visualization/docker-compose.metabase.yml restart
   ```

4. In Metabase, add a database:
   - Database type: DuckDB
   - Connection string: `jdbc:duckdb:/absolute/path/to/data/warehouse.duckdb`
   - Use the absolute path to your `data/warehouse.duckdb` file

### Option 2: Export to SQLite (Workaround)

If the JDBC driver doesn't work, you can export DuckDB to SQLite:

```bash
python -c "
import duckdb
import sqlite3

# Connect to DuckDB
duck_conn = duckdb.connect('data/warehouse.duckdb')

# Create SQLite database
sqlite_conn = sqlite3.connect('data/warehouse.sqlite')

# Export tables
tables = duck_conn.execute(\"SHOW TABLES\").fetchall()
for table in tables:
    table_name = table[0]
    df = duck_conn.execute(f'SELECT * FROM {table_name}').df()
    df.to_sql(table_name, sqlite_conn, if_exists='replace', index=False)

sqlite_conn.close()
duck_conn.close()
print('Exported to data/warehouse.sqlite')
"
```

Then connect Metabase to the SQLite file:
- Database type: SQLite
- Database file: `/absolute/path/to/data/warehouse.sqlite`

## Creating Your First Dashboard

1. After connecting to the database, click "Browse Data"
2. Explore the tables: `dim_users`, `fct_orders`
3. Create questions:
   - Total orders by status
   - Revenue by country
   - User signups over time
4. Combine questions into a dashboard

## Troubleshooting

- **Can't connect to DuckDB**: Ensure you're using the absolute path to the warehouse file
- **Driver not found**: Check that the JDBC driver JAR is in the correct location
- **Permission errors**: Ensure Docker has read access to the warehouse file

## Cloud Alternatives

- **Looker Studio (Google)**: Free, connects to BigQuery, Sheets, and more
- **Tableau**: Commercial BI tool with cloud options
- **Power BI**: Microsoft's BI platform
- **Apache Superset**: Open-source alternative to Metabase
- **Grafana**: Great for time-series and operational metrics




