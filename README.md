# 👁️ blueeye-siem

A lightweight SIEM built with **Python** and **FastAPI**: log collection, normalization, rule-based detection and alerting. Built as a learning project to understand how a SIEM works end to end.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![License](https://img.shields.io/badge/license-MIT-green)

> ⚠️ **Status:** in development. See the [roadmap](#️-roadmap) for what is done and what is planned.

---

## 📖 What is this?

A SIEM (Security Information and Event Management) does four main things:

1. **Collect** logs from different machines and services
2. **Normalize** them into a common format
3. **Store** and index the events
4. **Detect** suspicious behavior and **alert**

`blueeye-siem` implements this pipeline in a small, readable codebase. It is not meant to replace tools like Wazuh or Elastic Security; it is meant to show *how* they work.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Log source<br/>auth.log] --> B[Collector<br/>tail -f in Python]
    B -->|HTTP POST /ingest| C[FastAPI]
    C --> D[Parser<br/>regex + normalization]
    D --> E[(SQLite)]
    D --> F[Rule engine]
    E --> F
    F -->|alert| G[Terminal / Telegram]
```

| Component | Role |
|---|---|
| **Collector** | Reads a log file in real time and sends each new line to the API |
| **API (FastAPI)** | Receives raw logs at `/ingest` and exposes stored events at `/events` |
| **Parser** | Turns raw text into a structured, normalized event |
| **Storage (SQLite)** | Persists normalized events, indexed by IP and timestamp |
| **Rule engine** | Evaluates detection rules on each new event |
| **Alerts** | Prints to the terminal and optionally sends to Telegram |

### Normalized event schema

Every event is stored in a common format, so one rule works for any log source:

```json
{
  "timestamp": "2026-12-20T23:15:00+00:00",
  "host": "web01",
  "category": "authentication",
  "outcome": "failure",
  "user": "admin",
  "source_ip": "203.0.113.45",
  "raw": "Dec 20 23:15:00 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2"
}
```

## 🛡️ Detection rules

| Rule | Logic | MITRE ATT&CK |
|---|---|---|
| SSH brute force | 5 or more failed logins from the same IP within 2 minutes (with a 5-minute cooldown to avoid alert spam) | [T1110](https://attack.mitre.org/techniques/T1110/) |

More rules are planned, see the roadmap.

## 📁 Project structure

```
blueeye-siem/
├── app/
│   ├── main.py        # FastAPI app (/ingest, /events)
│   ├── db.py          # SQLite connection and queries
│   ├── parser.py      # Parsing and normalization
│   ├── rules.py       # Detection rules
│   └── alerts.py      # Terminal and Telegram alerts
├── collector/
│   └── collector.py   # Log file follower that sends to the API
├── data/              # SQLite database (ignored by git)
├── Dockerfile         # planned
├── docker-compose.yml # planned
└── requirements.txt
```

## 🚀 Getting started

### Requirements

- Python 3.11+
- Docker and Docker Compose (optional, planned)

### Run locally

```bash
git clone git@github.com:joaohenrique11/blueeye-siem.git
cd blueeye-siem

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mkdir -p data
uvicorn app.main:app --reload
```

The interactive API docs are available at <http://localhost:8000/docs>.

### Start the collector

In another terminal, point the collector at a log file:

```bash
source .venv/bin/activate
python collector/collector.py fake_auth.log
```

To monitor the real system log on Linux (requires permission to read it):

```bash
sudo .venv/bin/python collector/collector.py /var/log/auth.log
```

### Run with Docker (planned)

```bash
mkdir -p data
docker compose up --build
```

## 🧪 Testing the detection

Simulate an SSH brute force attack by appending fake failed logins to the file the collector is watching:

```bash
for i in 1 2 3 4 5 6; do
  echo "Dec 20 23:15:0$i web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2" >> fake_auth.log
done
```

You should see an alert like this in the API terminal:

```
🚨 Possible SSH brute force
IP 203.0.113.45 had 5 failures in 2 min (host: web01, MITRE T1110)
```

Check the stored events at <http://localhost:8000/events>.

> Only test against your own lab and machines you are authorized to test.

## 📲 Telegram alerts (optional)

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token
2. Get your chat ID
3. Set the environment variables before starting the API:

```bash
export TELEGRAM_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

Never commit these values. Keep them out of the repository (`.env` is already in `.gitignore`).

## 🗺️ Roadmap

- [ ] Log collector (file follower)
- [ ] Ingestion API and normalization (SSH auth logs)
- [ ] SQLite storage
- [ ] SSH brute force rule with deduplication
- [ ] Terminal and Telegram alerts
- [ ] Docker support
- [ ] Rules defined in YAML files
- [ ] Second log source (Nginx access logs)
- [ ] Rule: successful login after multiple failures
- [ ] Dashboard (Streamlit or Grafana)
- [ ] GeoIP enrichment (MaxMind GeoLite2)
- [ ] Threat intelligence lookup (known malicious IPs)
- [ ] Sigma rules support
- [ ] Windows events (Sysmon)
- [ ] Automated response (block IP)

## 🧰 Tech stack

- **Python** and **FastAPI** for the API and rule engine
- **SQLite** for storage
- **Docker / Docker Compose** for packaging (planned)
- **Requests** for the collector and Telegram alerts

## 📚 References

- [MITRE ATT&CK](https://attack.mitre.org/)
- [Elastic Common Schema (ECS)](https://www.elastic.co/guide/en/ecs/current/index.html)
- [SigmaHQ rules](https://github.com/SigmaHQ/sigma)
- [Wazuh](https://wazuh.com/) and [Security Onion](https://securityonionsolutions.com/), full-featured open source projects worth studying

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.