# mini-modern-data-stack

A fully working, zero-cloud, open-source demo repository showcasing the modern data stack end-to-end. Perfect for beginners who want to learn data engineering without incurring cloud costs.

## 🎯 What This Is

This repository demonstrates a complete data pipeline using only local and open-source tools:

- **Data Generation**: Python + Faker
- **Storage**: Local filesystem (Parquet files)
- **Transformations**: dbt Core + DuckDB
- **Warehouse**: DuckDB file
- **Orchestration**: Prefect (local)
- **Visualization**: Metabase (Docker)

All components run locally with no cloud dependencies or costs.

### Prerequisites

- Python 3.10 or higher
- Docker (for Metabase visualization - optional)
- Make (for convenience commands - or run scripts directly)

## 🚀 Quickstart

Get up and running in 5 commands:

```bash
# 1. Create virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
make generate

# 4. Stage data (convert CSV to Parquet)
make stage

# 5. Run transformations
make transform

# Or run everything at once:
make orchestrate
```

That's it! Your data pipeline is now running locally.

**Note**: The `make orchestrate` command runs all steps automatically (generate → stage → transform → test). For step-by-step execution, use the individual commands above.

## 📊 Architecture Diagram

```
┌─────────────────┐
│  Python + Faker │  Generate synthetic users & orders
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  data/raw/      │  CSV files (users.csv, orders.csv)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  move_to_lake   │  Validate & normalize → Parquet
│  (storage/)     │  - Column validation
│                 │  - Data normalization
│                 │  - Type conversion
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  data/staging/  │  Parquet files (users.parquet, orders.parquet)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  dbt + DuckDB   │  Transform: staging → marts
│  (transformation/)│  - Staging views (stg_*)
│                 │  - Marts tables (dim_*, fct_*)
│                 │  - Data quality tests
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  warehouse.duckdb│  Final tables: dim_users, fct_orders
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Prefect Flow   │  Orchestrate entire pipeline
│  (orchestration/)│  - Task scheduling
│                 │  - Error handling
│                 │  - Logging
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Metabase       │  Visualize & explore data
│  (visualization/)│  - Connect to warehouse.duckdb
│                 │  - Create dashboards
└─────────────────┘
```

## 📁 Repository Structure

```
mini-modern-data-stack/
├── .gitignore
├── README.md
├── LICENSE
├── requirements.txt
├── Makefile
│
├── data/
│   ├── raw/              # Generated CSV files
│   ├── staging/          # Parquet files (validated)
│   ├── curated/          # (Optional) Final curated data
│   └── warehouse.duckdb  # DuckDB warehouse (created at runtime)
│
├── ingestion/
│   ├── generate_data.py      # Generate synthetic data
│   └── stream_to_kafka.py    # OPTIONAL: Kafka streaming demo
│
├── storage/
│   └── move_to_lake.py       # Raw → Staging transformation
│
├── transformation/
│   └── dbt_project/
│       ├── dbt_project.yml
│       ├── profiles.yml
│       └── models/
│           ├── staging/
│           │   ├── stg_users.sql
│           │   ├── stg_orders.sql
│           │   └── schema.yml
│           └── marts/
│               ├── dim_users.sql
│               ├── fct_orders.sql
│               └── schema.yml
│
├── orchestration/
│   ├── prefect_flow.py       # Main orchestration flow
│   └── prefect_blocks.md     # Prefect setup guide
│
├── visualization/
│   ├── metabase_setup.md
│   └── docker-compose.metabase.yml
│
└── ops/
    ├── docker-compose.kafka.yml  # OPTIONAL: Kafka setup
    └── minio.env.example         # OPTIONAL: MinIO config
```

## 🛠️ Makefile Commands

```bash
make setup        # Create venv and install dependencies
make generate     # Generate sample data (users & orders)
make stage        # Move raw data to staging (Parquet)
make transform    # Run dbt transformations (run + test)
make orchestrate  # Run Prefect flow end-to-end
make clean        # Remove generated data files
```

## 📚 Detailed Usage

### 1. Generate Data

Generate synthetic user and order data:

```bash
make generate
# or
python ingestion/generate_data.py
```

This creates:
- `data/raw/users.csv` (1,000 users)
- `data/raw/orders.csv` (5,000 orders)

**Data Quality Notes**: The generated data intentionally includes some quality issues for testing:
- Missing or invalid emails (every 50th-100th user)
- Invalid order statuses (every 200th order)
- Missing amounts or invalid numeric values (every 75th-100th order)
- Invalid user_id references (some orders reference non-existent users)

These issues are handled by the validation and transformation layers.

### 2. Stage Data

Move and validate raw data to staging:

```bash
make stage
# or
python storage/move_to_lake.py
```

This:
- Validates column structure
- Normalizes data (trim strings, lowercase emails, parse timestamps)
- Converts to Parquet format
- Outputs to `data/staging/`

### 3. Transform Data

Run dbt transformations:

```bash
make transform
# or
cd transformation/dbt_project && dbt run && dbt test
```

This creates:
- **Staging models** (views): `stg_users`, `stg_orders`
  - Read from Parquet files in `data/staging/`
  - Apply basic cleaning and normalization
- **Marts models** (tables): `dim_users`, `fct_orders`
  - `dim_users`: User dimension table with validated emails
  - `fct_orders`: Orders fact table joined with user data
- Runs data quality tests (not_null, unique, accepted_values)

### 4. Orchestrate Pipeline

Run the complete pipeline with Prefect:

```bash
make orchestrate
# or
python orchestration/prefect_flow.py
```

This orchestrates all steps:
1. Generate data
2. Move to staging
3. Run dbt transformations
4. Run dbt tests

### 5. Visualize Data

Start Metabase:

```bash
docker compose -f visualization/docker-compose.metabase.yml up -d
```

Then open http://localhost:3000 and connect to `data/warehouse.duckdb`.

See `visualization/metabase_setup.md` for detailed connection instructions.

## ☁️ Cloud Alternatives

This repository uses local/open-source tools. Here's how each component maps to cloud alternatives:

| Component | Local/Open-Source | Cloud Alternative |
|-----------|------------------|-------------------|
| **Data Generation** | Python + Faker | Cloud Functions, Lambda, Airflow DAGs |
| **Storage** | Local filesystem | S3 (AWS), GCS (Google), Azure Blob |
| **Data Lake** | Local Parquet files | S3 + Iceberg/Delta Lake, GCS + BigLake |
| **Transformations** | dbt Core + DuckDB | dbt Cloud + BigQuery/Snowflake/Redshift |
| **Warehouse** | DuckDB file | BigQuery, Snowflake, Redshift, Databricks |
| **Orchestration** | Prefect (local) | Prefect Cloud, Airflow (Composer), Dagster Cloud |
| **Visualization** | Metabase (Docker) | Looker Studio, Tableau Cloud, Power BI, Looker |

### Migration Path

To migrate to cloud:

1. **Storage**: Replace local filesystem with S3/GCS
2. **Warehouse**: Replace DuckDB with BigQuery/Snowflake
3. **Orchestration**: Deploy Prefect to cloud or use Airflow
4. **Visualization**: Connect Metabase to cloud warehouse, or use Looker Studio/Tableau

The dbt models can remain largely unchanged - just update the `profiles.yml` to point to your cloud warehouse.

## 🔧 Optional Components

### Kafka Streaming (Optional)

For real-time data streaming demo:

```bash
# Start Kafka
docker compose -f ops/docker-compose.kafka.yml up -d

# Stream data to Kafka
python ingestion/stream_to_kafka.py
```

### MinIO Object Storage (Optional)

For S3-compatible object storage:

1. Copy `ops/minio.env.example` to `.env`
2. Uncomment MinIO service in `visualization/docker-compose.metabase.yml`
3. Start services: `docker compose -f visualization/docker-compose.metabase.yml up -d`

Access MinIO console at http://localhost:9001 (default: minioadmin/minioadmin)

## 🐛 Troubleshooting

### Python Version

Requires Python 3.10+. Check your version:

```bash
python --version
```

### Virtual Environment Issues

If `pip install` fails:

```bash
python -m venv .venv --clear
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### DuckDB Path Issues

If dbt can't find the warehouse:

1. Ensure you're running dbt from `transformation/dbt_project/`
2. Check that `profiles.yml` has the correct path (absolute or relative)
   - The default uses an absolute path: `/path/to/project/data/warehouse.duckdb`
   - You can use a relative path: `../../../data/warehouse.duckdb`
3. Verify the path exists: `ls -la data/warehouse.duckdb` (from project root)
4. The warehouse file is created automatically when you run `make transform` or `make orchestrate`

### dbt Connection Errors

If dbt can't connect to DuckDB:

```bash
cd transformation/dbt_project
dbt debug  # Check connection
dbt deps   # Install dependencies (if any)
```

### Prefect Flow Errors

If Prefect flow fails:

1. Check that all previous steps completed successfully
2. Verify paths in `prefect_flow.py` are correct
3. Run each step manually to isolate the issue

### Metabase Connection Issues

If Metabase can't connect to DuckDB:

1. Use the **absolute path** to `warehouse.duckdb` (not relative)
2. Ensure the file exists: `ls -la data/warehouse.duckdb`
3. Check Docker volume mounts in `docker-compose.metabase.yml`
4. See `visualization/metabase_setup.md` for alternative connection methods

### macOS-Specific Issues

- **DuckDB**: May need to install via Homebrew if Python package fails
- **Docker**: Ensure Docker Desktop is running
- **Permissions**: May need to grant Docker access to the project directory

### Windows-Specific Issues

- **Path separators**: Use forward slashes in paths (Python handles this)
- **Docker**: Use WSL2 for best compatibility
- **Activate venv**: Use `.venv\Scripts\activate` instead of `source .venv/bin/activate`

## 📖 Learning Resources

- **dbt**: [dbt Documentation](https://docs.getdbt.com/)
- **DuckDB**: [DuckDB Documentation](https://duckdb.org/docs/)
- **Prefect**: [Prefect Documentation](https://docs.prefect.io/)
- **Metabase**: [Metabase Documentation](https://www.metabase.com/docs/)

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Built with:
- [Faker](https://faker.readthedocs.io/) - Synthetic data generation
- [DuckDB](https://duckdb.org/) - Analytical database
- [dbt](https://www.getdbt.com/) - Data transformation
- [Prefect](https://www.prefect.io/) - Workflow orchestration
- [Metabase](https://www.metabase.com/) - Data visualization

---

**Happy data engineering! 🚀**
