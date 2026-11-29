# PayFlow Analytics

Base inicial para o desafio tecnico Full Stack do repositorio
`justosefaz-desafio-tec`.

O produto sera uma plataforma de gerenciamento de pagamentos para pequenos
negocios. O fluxo vertical prioritario e:

```text
produto -> pedido -> pagamento em sandbox -> persistencia -> status -> dashboard
```

## Status atual

- Fase 0 concluida: proposta de produto e escopo inicial definidos.
- Gateway principal escolhido para o MVP: Pagsmile, em ambiente de testes.
- Fase 1 em andamento: estrutura monorepo, API FastAPI, frontend Next.js e
  PostgreSQL local.
- Nenhuma credencial de gateway deve ser versionada.

A integracao ainda nao esta implementada. As decisoes e pontos que precisam ser
confirmados na documentacao oficial estao em
[`docs/gateway-integration-notes.md`](docs/gateway-integration-notes.md).

## Fluxo de branches

- `main`: branch estavel para demonstracao.
- `dev/testes`: branch de desenvolvimento e validacao incremental.
- `feature/*`: branches curtas criadas a partir de `dev/testes`.
- Pull Requests devem ser usados para revisar mudancas antes de chegar em
  `main`.

O CI roda em `main`, `dev/testes` e em Pull Requests.

## Stack

- **Backend:** Python 3.12+, FastAPI, Pydantic Settings, SQLAlchemy 2.x,
  Alembic e HTTPX.
- **Frontend:** Next.js App Router, TypeScript e Tailwind CSS.
- **Dados:** PostgreSQL.
- **Execucao:** Docker Compose.
- **Qualidade:** Pytest, Ruff e GitHub Actions.

## Estrutura

```text
backend/
  app/
    api/
    analytics/
    core/
    integrations/
    models/
    repositories/
    schemas/
    services/
    main.py
  alembic/
  tests/
frontend/
  src/app/
docs/
docker-compose.yml
```

As pastas de dominio ja aparecem na arquitetura para manter limites claros,
mesmo antes da implementacao dos casos de uso.

## Executar localmente

### Opcao recomendada: Docker Compose

1. Copie `.env.example` para `.env`.
2. Preencha credenciais de sandbox somente se for executar a integracao.
3. Suba os servicos:

```bash
docker compose up --build
```

Enderecos locais:

- Frontend: <http://localhost:3000>
- API: <http://localhost:8000>
- OpenAPI: <http://localhost:8000/docs>
- PostgreSQL: `localhost:5432`

### Executar sem Docker

Backend:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Git Bash: source .venv/Scripts/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Frontend, em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

O banco local ainda precisa estar disponivel para as etapas de persistencia.

## Validacao

Backend:

```bash
cd backend
pytest
ruff check .
```

Frontend:

```bash
cd frontend
npm run build
```

## Seguranca

- O frontend nunca chama o gateway diretamente.
- Valores, status e identificadores serao validados no backend.
- Nenhum PAN, CVV, token ou chave deve aparecer em logs, commits ou exemplos.
- Pagamentos em sandbox nao representam movimentacao financeira real.

## Proximos passos

1. Confirmar credenciais e capacidades do sandbox Pagsmile.
2. Criar models, primeira migration e contratos de produtos/pedidos.
3. Implementar o adaptador `PaymentGateway` com testes mockados.
4. Fechar o checkout ponta a ponta antes de expandir o dashboard.
