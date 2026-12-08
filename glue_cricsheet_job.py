import sys
import json
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.context import SparkContext
from pyspark.sql import functions as F

args = getResolvedOptions(sys.argv, ["JOB_NAME", "RAW_BUCKET", "PROCESSED_BUCKET"])
sc = SparkContext()
glue_context = GlueContext(sc)
spark = glue_context.spark_session
job = Job(glue_context)
job.init(args["JOB_NAME"], args)

raw_path = f"s3://{args['RAW_BUCKET']}/cricsheet/raw/*.json"
processed_path = f"s3://{args['PROCESSED_BUCKET']}/parquet/matches/"

raw = spark.read.option("multiLine", "true").json(raw_path)
rows = raw.select(
    F.col("info.teams").getItem(0).alias("team1"),
    F.col("info.teams").getItem(1).alias("team2"),
    F.col("info.venue").alias("venue"),
    F.col("info.competition").alias("competition"),
    F.col("info.season").alias("season"),
    F.col("info.outcome.winner").alias("winner"),
)

rows.coalesce(1).write.mode("overwrite").parquet(processed_path)
job.commit()
