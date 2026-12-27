"""Send the newest column from each source to Instapaper, which syncs to a Kobo.

With --log-only, new columns are only logged, to find out when they are published.
"""

import base64
import csv
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Each source has a page that links to its newest column, and a pattern for that link.
SOURCES = [
    {
        "name": "Youp van 't Hek",
        "page": "https://youp.nl/columns",
        "link": r'href="((?:https://youp\.nl)?/columns/[a-z0-9-]+)"',
    },
]

# Remembers when each column was first seen and sent (Dutch time). Sent columns are
# skipped, because re-adding a URL marks it as unread in Instapaper.
LOG_FILE = Path(__file__).with_name("log.csv")
FIELDS = ["source", "url", "first_seen", "sent"]


def read_log():
    if not LOG_FILE.exists():
        return []
    with LOG_FILE.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_log(rows):
    with LOG_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def now():
    return datetime.now(ZoneInfo("Europe/Amsterdam")).strftime("%Y-%m-%d %H:%M")


def newest_column(source):
    request = urllib.request.Request(source["page"], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        html = response.read().decode("utf-8", "replace")
    match = re.search(source["link"], html)
    if not match:
        raise RuntimeError("no column found; the site may have changed")
    return urllib.parse.urljoin(source["page"], match.group(1))


def save_to_instapaper(url, user, password):
    login = base64.b64encode(f"{user}:{password}".encode()).decode()
    request = urllib.request.Request(
        "https://www.instapaper.com/api/add",
        data=urllib.parse.urlencode({"url": url}).encode(),
        headers={"Authorization": f"Basic {login}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    if status in (401, 403):
        raise RuntimeError("Instapaper rejected the login; check the two secrets")
    if status != 201:
        raise RuntimeError(f"unexpected response from Instapaper: {status}")


def main():
    log_only = "--log-only" in sys.argv[1:]
    user = os.environ.get("INSTAPAPER_USERNAME")
    password = os.environ.get("INSTAPAPER_PASSWORD")
    if not log_only and not (user and password):
        sys.exit("INSTAPAPER_USERNAME or INSTAPAPER_PASSWORD is missing.")

    rows = read_log()
    failed = False
    for source in SOURCES:
        name = source["name"]
        try:
            url = newest_column(source)
            row = next((row for row in rows if row["url"] == url), None)
            if row is None:
                row = {"source": name, "url": url, "first_seen": now(), "sent": ""}
                rows.append(row)
                write_log(rows)
                print(f"{name}: new column: {url}")
            if row["sent"]:
                print(f"{name}: already sent: {url}")
            elif not log_only:
                save_to_instapaper(url, user, password)
                row["sent"] = now()
                write_log(rows)
                print(f"{name}: saved to Instapaper: {url}")
        except (OSError, RuntimeError) as error:
            print(f"{name}: FAILED: {error}")
            failed = True
    sys.exit(failed)


if __name__ == "__main__":
    main()
