from app.parser import parse_line

HOST = "web01"
LIMITE = 5

falhas = {}

with open("fake_auth.log", "r") as arquivo:
    for linha in arquivo:
        evento = parse_line(linha, HOST)
        if evento is None:
            continue
        if evento["outcome"] == "failure":
            ip = evento["source_ip"]
            falhas[ip] = falhas.get(ip, 0) + 1

for ip, total in falhas.items():
    print(f"{ip}: {total} falhas")
    if total >= LIMITE:
        print(f"ALERTA: Possible SSH brute force from {ip}")