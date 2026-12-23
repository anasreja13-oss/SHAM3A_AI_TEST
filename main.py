"""SHAM3A AI TEST: produces a real video locally. It contains no publishing code.

Usage: main.py [--format short|long] [--type TYPE|all] [--date YYYY-MM-DD]
"""
import argparse
import json
import sys
from datetime import datetime, timezone

import config
from core import pipeline, timeutil
from core.logger import get_logger
from core.settings import TYPES, load_settings
from database.database import Database


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=["short", "long"], default="short")
    parser.add_argument("--type", choices=[*TYPES, "all"], default=None)
    parser.add_argument("--date", default=None)
    args = parser.parse_args(argv)
    log = get_logger(config.LOGS)
    settings = load_settings()
    day = args.date or timeutil.local_now(settings).date().isoformat()
    db = Database(config.STATE_DB)
    stamp = datetime.now(timezone.utc).strftime("%H%M%S")
    results, failures = [], []
    for kind in (TYPES if args.type == "all" else [args.type]):
        run_id = f"test-{day}-{stamp}-{kind or 'auto'}"
        try:
            results.append(pipeline.produce(settings, db, run_id, day, config.OUTPUT, log, args.format, kind))
        except Exception as exc:
            log.error("فشل %s: %s", run_id, exc)
            db.log_error(run_id, "produce", str(exc))
            failures.append(f"{run_id}: {exc}")
    db.close()
    lines = ["# تقرير نسخة TEST", "", "لم يُنشر أي شيء: هذه النسخة لا تحتوي على كود نشر.", ""]
    for r in results:
        lines += [f"## {r['run_id']}", f"- العنوان: {r['metadata']['title']}", f"- محرك الصوت: {r['voice_engine']}",
                  f"- فحص الفيديو: `{json.dumps(r['checks'], ensure_ascii=False)}`", ""]
    lines += [f"- فشل: {f}" for f in failures]
    (config.OUTPUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
