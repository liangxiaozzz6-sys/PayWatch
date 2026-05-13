"""APScheduler 生命周期管理"""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def start_scheduler():
    from scheduler.jobs import check_rate_alerts
    from scheduler.weekly_report import push_weekly_reports
    from scheduler.sedimentation_job import run_sedimentation_mining

    scheduler.add_job(
        check_rate_alerts,
        IntervalTrigger(minutes=5),
        id="check_rate_alerts",
        replace_existing=True,
    )
    scheduler.add_job(
        push_weekly_reports,
        CronTrigger(day_of_week="mon", hour=9, minute=0),
        id="push_weekly_reports",
        replace_existing=True,
    )
    scheduler.add_job(
        run_sedimentation_mining,
        CronTrigger(hour=2, minute=0),
        id="sedimentation_mining",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started")


def stop_scheduler():
    scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped")
