"""Inventory every pytest warning without filtering or suppressing categories."""

import json
import os
from collections import Counter
from pathlib import Path

COUNTS = Counter()


def pytest_warning_recorded(warning_message, when, nodeid, location):
    item = warning_message
    COUNTS[(item.category.__name__, str(item.message), item.filename)] += 1


def pytest_sessionfinish(session, exitstatus):
    output = Path(os.environ["DP_WARNINGS_JSON"])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "total": sum(COUNTS.values()),
                "warnings": [
                    {
                        "category": key[0],
                        "message": key[1],
                        "file": key[2],
                        "count": count,
                    }
                    for key, count in sorted(COUNTS.items())
                ],
            },
            indent=2,
        )
        + "\n"
    )
