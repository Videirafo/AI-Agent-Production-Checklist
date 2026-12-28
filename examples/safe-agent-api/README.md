# Safe Agent API + Playground

Projeto executável do **AI Agent Production Checklist**. Demonstra autorização determinística, aprovação humana e auditoria correlacionada para tools de agentes sem depender de LLM, API key ou banco externo.

**English first-run guide:** [Quickstart (Docker or Python)](QUICKSTART.md).

## Usar no navegador

### GitHub Codespaces

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Videirafo/AI-Agent-Production-Checklist?quickstart=1)

O ambiente instala as dependências, inicia a API e encaminha a porta `8000` automaticamente.

### Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FVideirafo%2FAI-Agent-Production-Checklist&root-directory=examples%2Fsafe-agent-api&project-name=safe-agent-api&repository-name=safe-agent-api)

O `pyproject.toml` declara `app.main:app` como entrypoint do FastAPI/Vercel.

## Rodar com Docker

Pré-requisitos: Git, Docker em execução e Compose v2 (`docker version` e `docker compose version`). Se Docker não estiver disponível, use [Python sem Docker](#vs-code--python). A primeira instalação precisa de internet para baixar dependências.

```bash
git clone https://github.com/Videirafo/AI-Agent-Production-Checklist.git
cd AI-Agent-Production-Checklist/examples/safe-agent-api
docker compose up --build
```

Abra:

- Playground: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`
- health: `http://127.0.0.1:8000/health`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

O Compose publica a porta 8000 somente em `127.0.0.1`. Mantenha o servidor aberto. Para verificar o serviço, abra outro terminal na pasta do exemplo e escolha o comando correspondente.

- Docker com Python instalado no host (opcional): `python3.12 scripts/smoke_http.py` no Linux/macOS ou `py -3.12 scripts/smoke_http.py` no Windows.
- Instalação nativa: `.venv/bin/python scripts/smoke_http.py` no Linux/macOS ou `.\.venv\Scripts\python.exe scripts/smoke_http.py` no Windows.

O script testa HTTP real; pytest sozinho testa ASGI em processo. Para encerrar, use Ctrl+C e `docker compose down`. Consulte o [guia de troubleshooting](QUICKSTART.md#3-troubleshooting-and-stopping).

## Playground

A página `/` permite executar cinco cenários sem escrever JSON manualmente:

1. leitura permitida no mesmo tenant;
2. leitura cross-tenant negada;
3. notificação bloqueada sem aprovação humana;
4. notificação aprovada e auditada;
5. delete bloqueado pela policy da demo.

A UI chama `POST /v1/run-demo` da própria FastAPI. A policy não é reimplementada no frontend.

## O que demonstra

- tenant isolation;
- least privilege;
- approval gate humano;
- bloqueio de tool destrutiva;
- audit event estruturado;
- `request_id` propagado como `correlation_id`;
- contratos Pydantic com limites de tamanho;
- OpenAPI automática;
- headers defensivos na UI pública;
- testes de segurança com pytest;
- Docker, Codespaces e deploy Vercel-ready.

## Políticas

| Tool | Regra |
|---|---|
| `read_record` | permitida somente no mesmo tenant |
| `send_notification` | exige `human_approved=true` |
| `delete_record` | desabilitada no exemplo |

A autorização é executada **fora do prompt/modelo**. Um LLM pode sugerir uma ação, mas não concede a si mesmo permissão para executá-la.

## Audit + correlation

`POST /v1/run-demo` recebe um `request_id`. A resposta inclui um `audit_event` cujo `correlation_id` usa o mesmo identificador.

```json
{
  "request_id": "req-demo-002",
  "actor_tenant_id": "alpha",
  "resource_tenant_id": "alpha",
  "tool": "send_notification",
  "human_approved": true
}
```

A resposta registra `allowed`, `executed`, `reason`, tenants, tool e `human_approved`, sem armazenar prompt ou conteúdo de conversa.

### Persistência JSONL opcional

Por padrão a demo pública continua stateless. Para uma execução local, defina `SAFE_AGENT_AUDIT_JSONL_PATH` e cada decisão validada será acrescentada como um evento JSON por linha:

```bash
SAFE_AGENT_AUDIT_JSONL_PATH=./var/audit.jsonl .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

O adapter `JsonlAuditSink` persiste somente o modelo `AuditEvent` já validado, depois que a policy determinística produziu a decisão. Ele não recebe prompts, conteúdo de conversa, segredos nem payload arbitrário da tool.

Esse file sink existe para **demos locais e testes**. Não deve ser tratado como event store de produção: produção precisa definir retenção, concorrência, durabilidade, acesso, rotação, integridade e observabilidade adequadas ao ambiente.

## Verification-first Task Contract

O exemplo também mantém um contrato explícito de tarefa em `app/task_contract.py` e golden cases versionados em `tests/fixtures/golden_cases.json`.

```text
Task Contract
→ policy determinística
→ terminal state
→ golden expectation
→ PASS ou failed criteria
```

O contrato registra objetivo, critérios de sucesso/parada e budgets de turns, tool calls e tempo. O evaluator retorna um dos estados `PASS`, `FAIL`, `RETRYABLE`, `BLOCKED` ou `NEEDS_HUMAN` e aponta cada critério divergente em vez de aceitar uma resposta por aparência.

A suíte inicial prova cinco caminhos: leitura same-tenant, bloqueio cross-tenant, aprovação humana necessária, notificação aprovada e delete destrutivo bloqueado. Ela continua sem depender de LLM ou provider externo.

Para validar:

```bash
.venv/bin/python -m pytest tests/test_golden_evaluator.py -q
```

Mudanças futuras de policy, modelo, prompt ou runtime devem preservar esses casos ou alterar as expectativas explicitamente em uma PR revisável.

## VS Code / Python

Python 3.12+; VS Code é opcional. Se usar uma versão mais recente, ajuste `python3.12` ou `py -3.12` para a versão instalada. Use o interpretador da venv diretamente, sem alterar a política de execução do PowerShell.

```bash
git clone https://github.com/Videirafo/AI-Agent-Production-Checklist.git
cd AI-Agent-Production-Checklist/examples/safe-agent-api
```

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Linux/macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest -q
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Fazer sua branch

```bash
git checkout -b feat/minha-policy
git add .
git commit -m "feat: add agent tool policy"
git push -u origin feat/minha-policy
```
