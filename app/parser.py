import re
from datetime import datetime, timezone

SSH_REGEX = re.compile(
    r"(?P<result>Failed|Accepted) password for "
    r"(?:invalid user )?(?P<user>\S+) from "
    r"(?P<ip>\d+\.\d+\.\d+\.\d+)"
)

def parse_line(message, host):
    match = SSH_REGEX.search(message)
    if match is None:
        return None

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "host": host,
        "category": "authentication",
        "outcome": "failure" if match["result"] == "Failed" else "success",
        "user": match["user"],
        "source_ip": match["ip"],
        "raw": message,
    }