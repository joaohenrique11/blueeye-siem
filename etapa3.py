from app.db import init_db, insert_event, failures_by_ip
from app.parser import parse_line

HOST = "web01"
LIMITE = 5

init_db()

with open("fake_auth.log", "r") as arquivo:
    for linha in arquivo:
        evento = parse_line(linha, HOST)
        if evento is None:
            continue
        insert_event(evento)

for row in failures_by_ip():
    print(f"{row['source_ip']}: {row['total']} falhas")
    if row["total"] >= LIMITE:
        print(f"ALERTA: Possible SSH brute force from {row['source_ip']}")