import fcntl
import json
from pathlib import Path

from celery.beat import PersistentScheduler


class SingletonScheduler(PersistentScheduler):
    def setup_schedule(self):
        self.lock = Path(self.schedule_filename + ".lock").open("a")
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Beat already active") from exc
        super().setup_schedule()
        if "check-database" in self.schedule:
            count = self.schedule["check-database"].total_run_count
            print(json.dumps({"event": "beat", "dispatch_count": count}), flush=True)

    def tick(self, *args, **kwargs):
        delay = super().tick(*args, **kwargs)
        Path("/tmp/beat.tick").touch()
        return delay
