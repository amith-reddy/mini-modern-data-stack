.PHONY: setup generate stage transform orchestrate clean help

help:
	@echo "Available targets:"
	@echo "  setup       - Create virtual environment and install dependencies"
	@echo "  generate    - Generate sample data (users and orders)"
	@echo "  stage       - Move and transform raw data to staging (parquet)"
	@echo "  transform   - Run dbt transformations (run + test)"
	@echo "  orchestrate - Run Prefect flow end-to-end"
	@echo "  clean       - Remove generated data files and database"

setup:
	python3 -m venv .venv
	@echo "Virtual environment created. Activate with: source .venv/bin/activate"
	@echo "Then run: pip install -r requirements.txt"

generate:
	python ingestion/generate_data.py

stage:
	python storage/move_to_lake.py

transform:
	cd transformation/dbt_project && dbt run && dbt test

orchestrate:
	python orchestration/prefect_flow.py

clean:
	rm -f data/warehouse.duckdb
	rm -f data/staging/*.parquet
	rm -f data/curated/*.parquet
	rm -f data/raw/*.csv
	rm -f data/raw/*.json
	@echo "Cleaned generated data files"




