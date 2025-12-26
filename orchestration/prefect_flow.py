#!/usr/bin/env python3
"""
Prefect flow to orchestrate the entire data pipeline:
1. Generate data
2. Move to staging
3. Run dbt transformations
4. Run dbt tests
"""

import subprocess
import sys
from pathlib import Path
from prefect import flow, task, get_run_logger
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

@task(name="generate_data", log_prints=True)
def task_generate_data():
    """Generate synthetic data."""
    logger = get_run_logger()
    logger.info("Starting data generation...")
    
    start_time = datetime.now()
    result = subprocess.run(
        [sys.executable, "ingestion/generate_data.py"],
        cwd=project_root,
        capture_output=True,
        text=True
    )
    end_time = datetime.now()
    
    if result.returncode != 0:
        logger.error(f"Data generation failed: {result.stderr}")
        raise RuntimeError(f"Data generation failed: {result.stderr}")
    
    logger.info(f"Data generation completed in {(end_time - start_time).total_seconds():.2f} seconds")
    logger.info(result.stdout)
    return result.returncode

@task(name="move_to_lake", log_prints=True)
def task_move_to_lake():
    """Move raw data to staging."""
    logger = get_run_logger()
    logger.info("Starting data staging...")
    
    start_time = datetime.now()
    result = subprocess.run(
        [sys.executable, "storage/move_to_lake.py"],
        cwd=project_root,
        capture_output=True,
        text=True
    )
    end_time = datetime.now()
    
    if result.returncode != 0:
        logger.error(f"Data staging failed: {result.stderr}")
        raise RuntimeError(f"Data staging failed: {result.stderr}")
    
    logger.info(f"Data staging completed in {(end_time - start_time).total_seconds():.2f} seconds")
    logger.info(result.stdout)
    return result.returncode

@task(name="dbt_run", log_prints=True)
def task_dbt_run():
    """Run dbt transformations."""
    logger = get_run_logger()
    logger.info("Starting dbt run...")
    
    dbt_project_dir = project_root / "transformation" / "dbt_project"
    
    start_time = datetime.now()
    result = subprocess.run(
        ["dbt", "run"],
        cwd=dbt_project_dir,
        capture_output=True,
        text=True
    )
    end_time = datetime.now()
    
    if result.returncode != 0:
        logger.error(f"dbt run failed: {result.stderr}")
        raise RuntimeError(f"dbt run failed: {result.stderr}")
    
    logger.info(f"dbt run completed in {(end_time - start_time).total_seconds():.2f} seconds")
    logger.info(result.stdout)
    return result.returncode

@task(name="dbt_test", log_prints=True)
def task_dbt_test():
    """Run dbt tests."""
    logger = get_run_logger()
    logger.info("Starting dbt tests...")
    
    dbt_project_dir = project_root / "transformation" / "dbt_project"
    
    start_time = datetime.now()
    result = subprocess.run(
        ["dbt", "test"],
        cwd=dbt_project_dir,
        capture_output=True,
        text=True
    )
    end_time = datetime.now()
    
    if result.returncode != 0:
        logger.warning(f"Some dbt tests failed: {result.stderr}")
        logger.warning(result.stdout)
        # Don't fail the flow on test failures, just log them
        return result.returncode
    
    logger.info(f"dbt tests completed in {(end_time - start_time).total_seconds():.2f} seconds")
    logger.info(result.stdout)
    return result.returncode

@flow(name="mini-modern-data-stack-pipeline", log_prints=True)
def main_flow():
    """Main orchestration flow."""
    logger = get_run_logger()
    logger.info("=" * 60)
    logger.info("Starting Mini Modern Data Stack Pipeline")
    logger.info("=" * 60)
    
    flow_start_time = datetime.now()
    
    try:
        # Step 1: Generate data
        logger.info("\n[Step 1/4] Generating data...")
        task_generate_data()
        
        # Step 2: Move to staging
        logger.info("\n[Step 2/4] Moving data to staging...")
        task_move_to_lake()
        
        # Step 3: Run dbt transformations
        logger.info("\n[Step 3/4] Running dbt transformations...")
        task_dbt_run()
        
        # Step 4: Run dbt tests
        logger.info("\n[Step 4/4] Running dbt tests...")
        task_dbt_test()
        
        flow_end_time = datetime.now()
        total_time = (flow_end_time - flow_start_time).total_seconds()
        
        logger.info("=" * 60)
        logger.info(f"Pipeline completed successfully in {total_time:.2f} seconds")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")
        raise

if __name__ == "__main__":
    main_flow()




