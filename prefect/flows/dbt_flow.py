import subprocess
import os
from pathlib import Path
from dotenv import load_dotenv
from prefect import flow, task, get_run_logger

load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / ".env")

DBT_PROJECT_DIR = str(Path(__file__).parent.parent.parent / "dbt" / "ecommerce_dbt")

@task(retries=1, retry_delay_seconds=60)
def run_dbt_build():
    logger = get_run_logger()
    logger.info("Running dbt build...")

    env = os.environ.copy()

    result = subprocess.run(
        ["dbt", "build", "--profiles-dir", ".", "--exclude", "forecast_revenue", "forecast_demand"],
        cwd=DBT_PROJECT_DIR,
        capture_output=True,
        text=True,
        env=env
    )

    logger.info(result.stdout)

    if result.returncode != 0:
        logger.error(result.stderr)
        raise Exception("dbt build failed")

    logger.info("dbt build completed successfully")

@flow(name="dbt_flow")
def dbt_flow():
    logger = get_run_logger()
    logger.info("Starting dbt flow...")
    run_dbt_build()
    logger.info("dbt flow complete")

if __name__ == "__main__":
    dbt_flow()