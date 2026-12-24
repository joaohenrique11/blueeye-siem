import re

padrao = re.compile(r"Failed password for .* from (\d+\.\d+\.\d+\.\d+)")

falhas = {}

with open("fake_auth.log", "r") as arquivo:
    for linha in arquivo:
        resultado = padrao.search(linha)
        if resultado:
            ip = resultado.group(1)
            falhas[ip] = falhas.get(ip, 0) + 1

for ip, total in falhas.items():
    print(f"{ip}: {total} falhas")
    if total >= 5:
        print(f"ALERTA 🚨: Possible SSH brute force from {ip}")