# 👁️ blueeye-siem

🌐 **English** | [Português (Brasil)](README.pt-BR.md)

A lightweight SIEM built with **Python** and **FastAPI**: log collection, normalization, rule-based detection and alerting. Built as a learning project to understand how a SIEM works end to end.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![License](https://img.shields.io/badge/license-MIT-green)

> ⚠️ **Status:** in development. The parser, SQLite storage, ingestion API and log collector work today. The detection rules and alerts are next. See the Roadmap section below.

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

| Component | Role | Status |
|---|---|---|
| **Collector** | Reads a log file in real time and sends each new line to the API | ✅ Done |
| **Parser** | Turns raw text into a structured, normalized event | ✅ Done |
| **Storage (SQLite)** | Persists normalized events, indexed by IP and timestamp | ✅ Done |
| **API (FastAPI)** | Receives raw logs at `/ingest` and exposes stored events at `/events` | ✅ Done |
| **Rule engine** | Evaluates detection rules on each new event | 🚧 Next |
| **Alerts** | Prints to the terminal and optionally sends to Telegram | 🚧 Next |

### Normalized event schema

Every event is stored in a common format, so one rule works for any log source:

```json
{
  "timestamp": "2026-12-27T22:30:01+00:00",
  "host": "web01",
  "category": "authentication",
  "outcome": "failure",
  "user": "admin",
  "source_ip": "203.0.113.99",
  "raw": "Dec 27 22:30:01 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.99 port 4022 ssh2"
}
```

## 📁 Project structure

```
blueeye-siem/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI app (/ingest, /events)
│   ├── db.py          # SQLite connection and queries
│   ├── parser.py      # Parsing and normalization
│   ├── rules.py       # Detection rules (next)
│   └── alerts.py      # Terminal and Telegram alerts (next)
├── collector/
│   └── collector.py   # Follows a log file and sends new lines to the API
├── data/              # SQLite database, created automatically (ignored by git)
├── etapa1.py          # Learning script: count failed logins per IP
├── etapa2.py          # Learning script: same, using app/parser.py
├── etapa3.py          # Learning script: load fake_auth.log into SQLite
├── fake_auth.log      # Sample log for testing (ignored by git)
├── Dockerfile         # planned
├── docker-compose.yml # planned
└── requirements.txt
```

The `etapaN.py` scripts are the step-by-step versions used to build the project. They are kept as a record of how it evolved.

## 🚀 Getting started

### Requirements

- Python 3.11+
- On Ubuntu/Debian you may also need the venv module: `sudo apt install python3-venv`

### 1. Clone and set up the environment

**Linux / macOS**

```bash
git clone git@github.com:joaohenrique11/blueeye-siem.git
cd blueeye-siem

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
git clone git@github.com:joaohenrique11/blueeye-siem.git
cd blueeye-siem

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

The prompt should now start with `(.venv)`. The `data/` folder and the database are created automatically on the first run.

### 2. Start the API

From the project root, with the virtual environment active:

```bash
uvicorn app.main:app --reload
```

You should see `Uvicorn running on http://127.0.0.1:8000`. The `--reload` flag restarts the server automatically when you save a file. Stop it with `Ctrl + C`.

Open the interactive API docs at <http://localhost:8000/docs>.

### 3. Send a log line to the API

**Using the docs page:** open `POST /ingest`, click **Try it out** and send:

```json
{
  "host": "web01",
  "message": "Dec 27 22:30:01 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.99 port 4022 ssh2"
}
```

The response should be `{"status": "ok"}`. A message that is not an SSH login, such as `"hello"`, returns `{"status": "ignored"}` and is not stored.

**Using curl (Linux / macOS):**

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"host": "web01", "message": "Dec 27 22:30:01 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.99 port 4022 ssh2"}'
```

### 4. Read the stored events

Open <http://localhost:8000/events> in the browser, or use `GET /events` on the docs page. The newest events come first. To limit the number of results:

```
http://localhost:8000/events?limit=10
```

### 5. Run the collector

The collector watches a log file and sends every **new** line to the API, like `tail -f`. It starts at the end of the file, so it never re-sends old lines, it skips empty lines, and `Ctrl + C` stops it cleanly.

You need three terminals in the project root, all with the virtual environment active.

**Terminal 1: the API** (see step 2)

```bash
uvicorn app.main:app --reload
```

**Terminal 2: the collector**

The log file must exist before you start the collector:

```bash
touch fake_auth.log                              # Linux / macOS
python collector/collector.py fake_auth.log
```

```powershell
New-Item fake_auth.log -ItemType File -Force     # Windows (PowerShell)
python collector\collector.py fake_auth.log
```

You should see `Watching fake_auth.log...` and nothing else. It waits for new lines.

**Terminal 3: simulate an SSH brute force attack**

Append six failed logins from the same IP:

```bash
# Linux / macOS
echo "" >> fake_auth.log
for i in 1 2 3 4 5 6; do
  echo "Dec 31 00:10:0$i web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2" >> fake_auth.log
done
```

On Windows, `Add-Content` fails with "the file is being used by another process" while the collector holds the log open. Use Python to write to the file instead (this one-liner also works on Linux / macOS):

```powershell
python -c "from datetime import datetime; f = open('fake_auth.log', 'a'); f.write('\n'); [f.write(datetime.now().strftime('%b %d %H:%M:%S') + ' web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2\n') for _ in range(6)]; f.close()"
```

The collector prints one line per event:

```
{'status': 'ok'} <- Dec 31 00:10:01 web01 sshd[1234]: Failed password for invali
```

Check the stored events at <http://localhost:8000/events>.

### 6. Load a whole log file into the database (without the API)

The `etapa3.py` script reads `fake_auth.log`, parses every line and stores it in SQLite, then prints the failed logins per IP.

Create a sample log (do this while the collector is **not** running):

```bash
# Linux / macOS
for i in 1 2 3 4 5 6; do
  echo "Dec 27 22:40:0$i web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2" >> fake_auth.log
done
echo "Dec 27 22:41:00 web01 sshd[1234]: Accepted password for joao from 198.51.100.7 port 5000 ssh2" >> fake_auth.log
```

```powershell
# Windows (PowerShell)
1..6 | ForEach-Object { Add-Content fake_auth.log "Dec 27 22:40:0$_ web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.45 port 4022 ssh2" }
Add-Content fake_auth.log "Dec 27 22:41:00 web01 sshd[1234]: Accepted password for joao from 198.51.100.7 port 5000 ssh2"
```

Run it:

```bash
python etapa3.py
```

Expected output:

```
203.0.113.45: 6 falhas
ALERTA: Possible SSH brute force from 203.0.113.45
```

Each run inserts the events again, so the counts grow. To start over, stop the API and delete the database:

```bash
rm data/siem.db                # Linux / macOS
```

```powershell
Remove-Item data\siem.db       # Windows (PowerShell)
```

### Common problems

| Error | Cause and fix |
|---|---|
| `ModuleNotFoundError: No module named 'fastapi'` | The virtual environment is not active, or the libraries were not installed. Activate it and run `pip install -r requirements.txt`. |
| `ModuleNotFoundError: No module named 'app'` | You are not in the project root, or `app/__init__.py` is missing. |
| `Address already in use` | Another server is on port 8000. Close it or use `--port 8001`. |
| `ensurepip is not available` | Install the venv package: `sudo apt install python3-venv`, then recreate `.venv`. |
| `Failed to send ... Connection refused` (collector) | The API is not running, or it is on a different port. The collector sends to `http://localhost:8000/ingest`. |
| The collector prints nothing | It only reads lines added **after** it starts. Start the collector first, then append the log lines. |
| The collector re-sends old lines | `f.seek(0, 2)` is missing from `follow()` in `collector/collector.py`. Without it, the file is read from the start. |
| `Add-Content ... used by another process` (Windows) | The collector has the log open. Use the Python one-liner from step 5. |

## 🛡️ Detection rules (next)

| Rule | Logic | MITRE ATT&CK |
|---|---|---|
| SSH brute force | 5 or more failed logins from the same IP within 2 minutes (with a 5-minute cooldown to avoid alert spam) | [T1110](https://attack.mitre.org/techniques/T1110/) |

The brute force check currently exists only in the learning scripts (`etapa1.py` to `etapa3.py`) as a simple per-IP counter. Moving it into the API as a proper rule engine is the next milestone, with an alert like:

```
🚨 Possible SSH brute force
IP 203.0.113.45 had 5 failures in 2 min (host: web01, MITRE T1110)
```

> Only test against your own lab and machines you are authorized to test.

## 🗺️ Roadmap

- [x] Log parsing and normalization (SSH auth logs)
- [x] SQLite storage
- [x] Ingestion API (`/ingest`) and events API (`/events`)
- [x] Log collector (file follower)
- [ ] SSH brute force rule inside the API, with deduplication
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
- **Uvicorn** as the ASGI server
- **Requests** for the collector (and for Telegram alerts, planned)
- **Docker / Docker Compose** for packaging (planned)

## 📚 References

- [MITRE ATT&CK](https://attack.mitre.org/)
- [Elastic Common Schema (ECS)](https://www.elastic.co/guide/en/ecs/current/index.html)
- [SigmaHQ rules](https://github.com/SigmaHQ/sigma)
- [Wazuh](https://wazuh.com/) and [Security Onion](https://securityonionsolutions.com/), full-featured open source projects worth studying

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.