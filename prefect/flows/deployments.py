from prefect import flow, get_run_logger
from prefect import serve
from ingestion_flow import ingestion_flow
from dbt_flow import dbt_flow
from anomaly_flow import anomaly_flow
from forecast_flow import forecast_flow

@flow(name="daily_pipeline")
def daily_pipeline():
    logger = get_run_logger()
    logger.info("Starting daily pipeline...")
    ingestion_flow()
    dbt_flow()
    anomaly_flow()
    forecast_flow()
    logger.info("Daily pipeline complete")

if __name__ == "__main__":
    daily_pipeline.serve(
        name="daily-pipeline-deployment",
        cron="5 7 * * *"
    )