"""Helpers for the Spark lessons (043 to 047). Real PySpark 3.5 in local[2] mode. No cluster.

    make_spark(app, **conf)        one small SparkSession: local[2], UI off, 4 shuffle partitions
    plan_text(df, mode)            the plan of a DataFrame as a string (mode: simple, extended, formatted)
    physical_plan(df)              the physical plan text without the other plans
    JobCounter(spark)              count the jobs and stages that a block of code runs (no wall time)
    partition_sizes(df)            the number of rows in each partition, as a list
    exchange_count(df)             the number of shuffles in the simple plan (BroadcastExchange is not a shuffle)

Use ONE session for a whole test module (a pytest fixture with scope="module").
"""
import contextlib
import io
import os
import re
import sys
import time
import uuid


def make_spark(app="pipekit", **conf):
    # The worker processes must use the same Python as this program.
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    from pyspark.sql import SparkSession
    builder = (SparkSession.builder.master("local[2]").appName(app)
               .config("spark.ui.enabled", "false")
               .config("spark.ui.showConsoleProgress", "false")
               .config("spark.sql.shuffle.partitions", "4")
               .config("spark.default.parallelism", "4")
               .config("spark.driver.host", "127.0.0.1")
               .config("spark.driver.bindAddress", "127.0.0.1")
               .config("spark.driver.memory", "1g")
               .config("spark.sql.session.timeZone", "UTC"))
    for key, value in conf.items():
        builder = builder.config(key.replace("__", "."), value)
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    for key, value in conf.items():          # a session that already exists keeps its old settings, so set them again
        try:
            spark.conf.set(key.replace("__", "."), value)
        except Exception:
            pass                              # a static setting (for example driver memory) cannot change at run time
    return spark


def plan_text(df, mode="formatted"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        df.explain(mode=mode)
    return buffer.getvalue()


def physical_plan(df):
    """The physical plan as text. With AQE on, this is the plan BEFORE the run: it starts with AdaptiveSparkPlan."""
    return plan_text(df, "simple")


# A shuffle is an Exchange with one of these partitionings. BroadcastExchange copies a small table. It is not a shuffle of the big one.
SHUFFLE_LINE = re.compile(r"(?<![A-Za-z])Exchange\s+(hashpartitioning|rangepartitioning|RoundRobinPartitioning|SinglePartition)")


def exchange_count(df):
    """The number of shuffles in the simple physical plan."""
    return sum(1 for line in plan_text(df, "simple").splitlines() if SHUFFLE_LINE.search(line))


def partition_sizes(df):
    return df.rdd.glom().map(len).collect()


class JobCounter:
    """with JobCounter(spark) as jc: ... run an action ...
    Afterwards jc.jobs is the number of Spark jobs and jc.stages the number of stages (including skipped ones),
    jc.tasks the number of tasks in the stages that ran."""

    def __init__(self, spark):
        self.spark = spark
        self.sc = spark.sparkContext
        self.group = "pipekit-" + uuid.uuid4().hex[:8]
        self.jobs = 0
        self.stages = 0
        self.stages_run = 0
        self.tasks = 0

    def __enter__(self):
        self.sc.setJobGroup(self.group, "pipekit job counter")
        return self

    def _wait_for_the_listener_bus(self, tracker, limit=3.0):
        """The status tracker is filled from the listener bus, which runs in its own thread. A call that comes right after an
        action can see a job that is not finished or a job that is not yet listed. Wait a little, until the numbers stop changing."""
        deadline = time.time() + limit
        time.sleep(0.05)
        last = None
        stable = 0
        while time.time() < deadline:
            job_ids = list(tracker.getJobIdsForGroup(self.group))
            infos = [tracker.getJobInfo(j) for j in job_ids]
            finished = all(i is not None and i.status != "RUNNING" for i in infos)
            snapshot = (len(job_ids), finished)
            stable = stable + 1 if snapshot == last and finished else 0
            if stable >= 2:
                return
            last = snapshot
            time.sleep(0.02)

    def __exit__(self, *exc):
        tracker = self.sc.statusTracker()
        self._wait_for_the_listener_bus(tracker)
        job_ids = list(tracker.getJobIdsForGroup(self.group))
        self.jobs = len(job_ids)
        stage_ids = set()
        for job_id in job_ids:
            info = tracker.getJobInfo(job_id)
            if info is not None:
                stage_ids.update(info.stageIds)
        self.stages = len(stage_ids)
        for stage_id in stage_ids:
            info = tracker.getStageInfo(stage_id)
            if info is not None and info.numCompletedTasks > 0:
                self.stages_run += 1
                self.tasks += info.numTasks
        self.sc.setJobGroup(self.group + "-done", "done")
        return False
