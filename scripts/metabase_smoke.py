"""Exercise ephemeral Metabase against the published synthetic PostgreSQL marts."""

import json
import os
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:3000"


def api(path: str, payload: object = None, session: str | None = None) -> object:
    headers = {"Content-Type": "application/json"}
    if session:
        headers["X-Metabase-Session"] = session
    body = json.dumps(payload).encode() if payload is not None else None
    request = Request(BASE + path, data=body, headers=headers)
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def main() -> None:
    for _ in range(120):
        try:
            if api("/api/health").get("status") == "ok":
                break
        except (URLError, TimeoutError):
            pass
        time.sleep(5)
    else:
        raise RuntimeError("Metabase did not become healthy within 10 minutes")
    properties = api("/api/session/properties")
    token = properties.get("setup-token")
    # This account exists only inside the disposable CI container.
    password = "SyntheticPortfolioCI_42!"
    api(
        "/api/setup",
        {
            "token": token,
            "user": {
                "first_name": "Portfolio",
                "last_name": "CI",
                "email": "portfolio@example.invalid",
                "password": password,
            },
            "prefs": {
                "site_name": "Synthetic DeliveryPulse",
                "site_locale": "en",
                "allow_tracking": False,
            },
        },
    )
    session = api(
        "/api/session",
        {
            "username": "portfolio@example.invalid",
            "password": password,
        },
    )["id"]
    database = api(
        "/api/database",
        {
            "name": "Synthetic DeliveryPulse",
            "engine": "postgres",
            "details": {
                "host": "postgres",
                "port": 5432,
                "dbname": "delivery_pulse",
                "user": "portfolio_ci",
                "password": os.environ["POSTGRES_PASSWORD"],
                "ssl": False,
            },
        },
        session,
    )
    query = api(
        "/api/dataset",
        {
            "database": database["id"],
            "type": "native",
            "native": {
                "query": (
                    "SELECT COUNT(*) AS deliveries "
                    "FROM analytics.delivery_performance_mart"
                )
            },
            "parameters": [],
        },
        session,
    )
    assert query.get("status") == "completed", query.get("error")
    rows = query["data"]["rows"]
    assert rows == [[50000]], rows
    result = {
        "status": "PASS",
        "health": "ok",
        "postgres_query_rows": rows,
        "metabase_version": properties.get("version"),
        "scope": (
            "Real Metabase native SQL query; six portfolio figures are Python exports"
        ),
    }
    output = Path(os.environ["PORTFOLIO_OUTPUT"]) / "metabase-smoke.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print("METABASE_SMOKE", json.dumps(result))


if __name__ == "__main__":
    main()
