# Scheduler

Read this when adding a scheduled or recurring job.

Two backends. Both need PostgreSQL and run each job on only one instance.

- `PGQueuerScheduler` (`pgqueuer` extra): the default, because it is a stable release,
  upgrades its own tables and has no open advisory. Turns every trigger into cron:
  minute precision, always UTC.
- `APScheduler` (`apscheduler` extra): only for seconds or exact intervals.
  Pre-release with an open advisory (`PYSEC-2026-282`). Without registered database
  settings it keeps jobs in memory, which is safe for one instance only.

Without its extra, a backend imports as `None`.

## Define a job

```python
from appkit_commons.database.session import get_asyncdb_session
from appkit_commons.scheduler import CronTrigger, ScheduledService


class NightlyCleanup(ScheduledService):
    job_id = "nightly_cleanup"
    name = "Nightly cleanup"

    @property
    def trigger(self) -> CronTrigger:
        return CronTrigger(hour=2, minute=0)  # 02:00 UTC with PGQueuer

    async def execute(self, *args, **kwargs) -> None:
        async with get_asyncdb_session() as session:
            await my_entity_repo.delete_old_items(session)
```

## Start and stop

```python
from appkit_commons.registry import service_registry
from appkit_commons.scheduler import PGQueuerScheduler

scheduler = PGQueuerScheduler()
scheduler.add_service(NightlyCleanup())
service_registry().register(scheduler)

await scheduler.start()  # app lifespan
await scheduler.shutdown()  # on shutdown
```

`PGQueuerScheduler.start()` returns at once and connects in the background. A wrong
database setting or an exception in `execute()` only shows up in the log, so check
the log after adding a job.

## Triggers

```python
from datetime import date

from appkit_commons.scheduler import (
    CalendarIntervalTrigger,
    CronTrigger,
    IntervalTrigger,
)

CronTrigger(hour=2, minute=30)  # daily at 02:30
CronTrigger(day_of_week="mon", hour=9, minute=0)  # Mondays at 09:00; use day names
CronTrigger(minute="*/15")  # every 15 minutes
IntervalTrigger(minutes=5)  # every 5 minutes
IntervalTrigger(hours=2)  # every 2 hours, on the hour
CalendarIntervalTrigger(months=1, start_date=date(2026, 1, 1))  # 1st of each month
```

`CronTrigger` fields default to `*` (`second` to 0), so always set `minute` when you
set `hour`: `CronTrigger(hour=2)` runs every minute from 02:00 to 02:59.

Cron cannot express every interval. With `PGQueuerScheduler`:

| You write | It actually runs |
| --- | --- |
| `IntervalTrigger(minutes=90)` | hourly at minute 30 |
| `IntervalTrigger(minutes=45)` | at :00 and :45 (gaps of 45 and 15 minutes) |
| `IntervalTrigger(seconds=30)` | every minute |
| `IntervalTrigger(days=7)` | days 1, 8, 15, 22, 29 of each month |

Use an interval that divides the hour or day evenly, write a `CronTrigger`, or use
`APScheduler`. `start_time`, `end_time`, `timezone` and `jitter` are ignored too. Set
`start_date` on a `CalendarIntervalTrigger` for weeks, months or years, because its day
decides when the job runs.
