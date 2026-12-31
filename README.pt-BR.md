# 👁️ blueeye-siem

🌐 [English](README.md) | **Português (Brasil)**

Um SIEM leve construído com **Python** e **FastAPI**: coleta de logs, normalização, detecção baseada em regras e alertas. Criado como projeto de aprendizado para entender como um SIEM funciona de ponta a ponta.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![License](https://img.shields.io/badge/license-MIT-green)

> ⚠️ **Status:** em desenvolvimento. O parser, o armazenamento em SQLite e a API de ingestão já funcionam. O coletor, as regras de detecção e os alertas são os próximos passos. Veja a seção Roadmap abaixo.

---

## 📖 O que é isso?

Um SIEM (Security Information and Event Management) faz quatro coisas principais:

1. **Coletar** logs de diferentes máquinas e serviços
2. **Normalizar** os logs em um formato comum
3. **Armazenar** e indexar os eventos
4. **Detectar** comportamentos suspeitos e **alertar**

O `blueeye-siem` implementa esse fluxo em um código pequeno e legível. A proposta não é substituir ferramentas como Wazuh ou Elastic Security, e sim mostrar _como_ elas funcionam.

## 🏗️ Arquitetura

```mermaid
flowchart LR
    A[Fonte de log<br/>auth.log] --> B[Coletor<br/>tail -f em Python]
    B -->|HTTP POST /ingest| C[FastAPI]
    C --> D[Parser<br/>regex + normalização]
    D --> E[(SQLite)]
    D --> F[Motor de regras]
    E --> F
    F -->|alerta| G[Terminal / Telegram]
```

| Componente                 | Função                                                                 | Status       |
| -------------------------- | ---------------------------------------------------------------------- | ------------ |
| **Parser**                 | Transforma texto bruto em um evento estruturado e normalizado          | ✅ Pronto    |
| **Armazenamento (SQLite)** | Guarda os eventos normalizados, indexados por IP e horário             | ✅ Pronto    |
| **API (FastAPI)**          | Recebe logs brutos em `/ingest` e expõe os eventos salvos em `/events` | ✅ Pronto    |
| **Coletor**                | Lê um arquivo de log em tempo real e envia cada linha nova para a API  | 🚧 Próximo   |
| **Motor de regras**        | Avalia regras de detecção a cada novo evento                           | 📋 Planejado |
| **Alertas**                | Imprime no terminal e, opcionalmente, envia para o Telegram            | 📋 Planejado |

### Esquema do evento normalizado

Todo evento é guardado num formato comum, então uma regra funciona para qualquer fonte de log:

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

## 📁 Estrutura do projeto

```
blueeye-siem/
├── app/
│   ├── __init__.py
│   ├── main.py        # App FastAPI (/ingest, /events)
│   ├── db.py          # Conexão e consultas do SQLite
│   ├── parser.py      # Parsing e normalização
│   ├── rules.py       # Regras de detecção (planejado)
│   └── alerts.py      # Alertas no terminal e Telegram (planejado)
├── collector/
│   └── collector.py   # Lê o arquivo de log e envia para a API (próximo)
├── data/              # Banco SQLite, criado automaticamente (ignorado pelo git)
├── etapa1.py          # Script de aprendizado: conta logins falhos por IP
├── etapa2.py          # Script de aprendizado: o mesmo, usando app/parser.py
├── etapa3.py          # Script de aprendizado: carrega o fake_auth.log no SQLite
├── fake_auth.log      # Log de exemplo para testes (ignorado pelo git)
├── Dockerfile         # planejado
├── docker-compose.yml # planejado
└── requirements.txt
```

Os scripts `etapaN.py` são as versões passo a passo usadas para construir o projeto. Eles ficam no repositório como registro de como ele evoluiu.

## 🚀 Como começar

### Requisitos

- Python 3.11+
- No Ubuntu/Debian, você pode precisar também do módulo venv: `sudo apt install python3-venv`

### 1. Clone o repositório e prepare o ambiente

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

Se o PowerShell bloquear o script de ativação, rode isto uma vez e tente de novo:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

O prompt deve passar a começar com `(.venv)`. A pasta `data/` e o banco são criados automaticamente na primeira execução.

### 2. Suba a API

Na raiz do projeto, com o ambiente virtual ativo:

```bash
uvicorn app.main:app --reload
```

Deve aparecer `Uvicorn running on http://127.0.0.1:8000`. A opção `--reload` reinicia o servidor sozinho quando você salva um arquivo. Para parar, use `Ctrl + C`.

Abra a documentação interativa da API em <http://localhost:8000/docs>.

### 3. Envie uma linha de log para a API

**Pela página de documentação:** abra o `POST /ingest`, clique em **Try it out** e envie:

```json
{
  "host": "web01",
  "message": "Dec 27 22:30:01 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.99 port 4022 ssh2"
}
```

A resposta deve ser `{"status": "ok"}`. Uma mensagem que não seja um login SSH, como `"hello"`, retorna `{"status": "ignored"}` e não é salva.

**Pelo curl (Linux / macOS):**

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"host": "web01", "message": "Dec 27 22:30:01 web01 sshd[1234]: Failed password for invalid user admin from 203.0.113.99 port 4022 ssh2"}'
```

### 4. Leia os eventos salvos

Abra <http://localhost:8000/events> no navegador, ou use o `GET /events` na página de documentação. Os eventos mais novos aparecem primeiro. Para limitar a quantidade de resultados:

```
http://localhost:8000/events?limit=10
```

### 5. Carregue um arquivo de log inteiro no banco (sem a API)

O script `etapa3.py` lê o `fake_auth.log`, interpreta cada linha, salva no SQLite e mostra os logins falhos por IP.

Crie um log de exemplo:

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

Rode o script:

```bash
python etapa3.py
```

Saída esperada:

```
203.0.113.45: 6 falhas
ALERTA: Possible SSH brute force from 203.0.113.45
```

A cada execução os eventos são inseridos de novo, então as contagens crescem. Para recomeçar do zero, apague o banco:

```bash
rm data/siem.db                # Linux / macOS
```

```powershell
Remove-Item data\siem.db       # Windows (PowerShell)
```

### Problemas comuns

| Erro                                             | Causa e solução                                                                                                              |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'fastapi'` | O ambiente virtual não está ativo, ou as bibliotecas não foram instaladas. Ative-o e rode `pip install -r requirements.txt`. |
| `ModuleNotFoundError: No module named 'app'`     | Você não está na raiz do projeto, ou falta o `app/__init__.py`.                                                              |
| `Address already in use`                         | Outro servidor está usando a porta 8000. Feche-o ou use `--port 8001`.                                                       |
| `ensurepip is not available`                     | Instale o pacote do venv: `sudo apt install python3-venv` e recrie o `.venv`.                                                |

## 🛡️ Regras de detecção (planejado)

| Regra           | Lógica                                                                                                 | MITRE ATT&CK                                        |
| --------------- | ------------------------------------------------------------------------------------------------------ | --------------------------------------------------- |
| Brute force SSH | 5 ou mais logins falhos do mesmo IP em 2 minutos (com 5 minutos de intervalo para não repetir alertas) | [T1110](https://attack.mitre.org/techniques/T1110/) |

Hoje a checagem de brute force existe só nos scripts de aprendizado (`etapa1.py` a `etapa3.py`), como um simples contador por IP. Levá-la para dentro da API, como um motor de regras de verdade, é o próximo marco, com um alerta como:

```
🚨 Possible SSH brute force
IP 203.0.113.45 had 5 failures in 2 min (host: web01, MITRE T1110)
```

> Teste apenas no seu próprio laboratório e em máquinas que você tem autorização para testar.

## 🗺️ Roadmap

- [x] Parsing e normalização de logs (autenticação SSH)
- [x] Armazenamento em SQLite
- [x] API de ingestão (`/ingest`) e API de eventos (`/events`)
- [ ] Coletor de logs (acompanha o arquivo)
- [ ] Regra de brute force SSH dentro da API, com deduplicação
- [ ] Alertas no terminal e no Telegram
- [ ] Suporte a Docker
- [ ] Regras definidas em arquivos YAML
- [ ] Segunda fonte de log (access log do Nginx)
- [ ] Regra: login com sucesso após várias falhas
- [ ] Dashboard (Streamlit ou Grafana)
- [ ] Enriquecimento com GeoIP (MaxMind GeoLite2)
- [ ] Consulta de threat intelligence (IPs maliciosos conhecidos)
- [ ] Suporte a regras Sigma
- [ ] Eventos do Windows (Sysmon)
- [ ] Resposta automática (bloquear IP)

## 🧰 Tecnologias

- **Python** e **FastAPI** para a API e o motor de regras
- **SQLite** para armazenamento
- **Uvicorn** como servidor ASGI
- **Requests** para o coletor e os alertas do Telegram (planejado)
- **Docker / Docker Compose** para empacotamento (planejado)

## 📚 Referências

- [MITRE ATT&CK](https://attack.mitre.org/)
- [Elastic Common Schema (ECS)](https://www.elastic.co/guide/en/ecs/current/index.html)
- [Regras do SigmaHQ](https://github.com/SigmaHQ/sigma)
- [Wazuh](https://wazuh.com/) e [Security Onion](https://securityonionsolutions.com/), projetos open source completos que valem o estudo

## 📄 Licença

Este projeto está licenciado sob a Licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
 