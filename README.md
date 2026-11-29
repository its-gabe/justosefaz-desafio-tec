# PayFlow Analytics

Aplicacao Full Stack para o desafio tecnico do repositorio
`justosefaz-desafio-tec`.

O produto sera uma plataforma de gerenciamento de pagamentos para pequenos
negocios. O fluxo vertical prioritario e:

```text
produto -> pedido -> pagamento em sandbox -> persistencia -> status -> dashboard
```

## Status atual

- Fase 0 concluida: proposta de produto e escopo inicial definidos.
- Gateway principal escolhido para o MVP: Pagsmile, em ambiente de testes.
- Fases 1 a 5 iniciadas: dominio persistido, API de pedidos e pagamentos,
  adaptador Pagsmile, webhook assinado e checkout responsivo.
- Nenhuma credencial de gateway deve ser versionada.

O adaptador usa o fluxo de checkout documentado da Pagsmile (`/trade/create`),
consulta (`/trade/query`) e notificacao assinada. A validacao ponta a ponta
depende de credenciais de sandbox e de uma URL publica para o webhook. As
decisoes e limitacoes estao em
[`docs/gateway-integration-notes.md`](docs/gateway-integration-notes.md).

## Fluxo de branches

- `main`: branch estavel para demonstracao.
- `dev/testes`: branch de desenvolvimento e validacao incremental.
- `feature/*`: branches curtas criadas a partir de `dev/testes`.
- Pull Requests devem ser usados para revisar mudancas antes de chegar em
  `main`.

O CI roda em `main`, `dev/testes` e em Pull Requests.

## Stack

- **Backend:** Python 3.11+ (CI em 3.12), FastAPI, Pydantic Settings, SQLAlchemy 2.x,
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
  src/lib/
docs/
docker-compose.yml
```

As pastas de dominio ja aparecem na arquitetura para manter limites claros,
mesmo antes da implementacao dos casos de uso.

## Executar localmente

### Opcao recomendada: Docker Compose

1. Copie `.env.example` para `.env`.
2. Preencha as credenciais de sandbox somente se for executar uma cobranca.
3. Suba os servicos:

```bash
docker compose up --build
```

Enderecos locais:

- Frontend: <http://localhost:3000>
- API: <http://localhost:8000>
- OpenAPI: <http://localhost:8000/docs>
- PostgreSQL: `localhost:5432`

O container da API executa `alembic upgrade head` antes de iniciar o
Uvicorn. A migration inicial cria o dominio e carrega tres produtos de
demonstracao.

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

### Endpoints principais

- `GET /api/v1/products`: catalogo ativo.
- `POST /api/v1/orders`: cria pedido e calcula o total no backend.
- `GET /api/v1/orders/{order_id}`: consulta pedido.
- `POST /api/v1/payments`: cria tentativa Pagsmile. Envie
  `Idempotency-Key` no header.
- `GET /api/v1/payments/{payment_id}`: consulta pagamento local.
- `POST /api/v1/payments/{payment_id}/sync`: consulta o status no gateway.
- `POST /api/v1/webhooks/pagsmile`: recebe notificacoes assinadas.
- `GET /api/v1/dashboard/summary`: indicadores basicos e atividade recente.

Sem credenciais de sandbox, uma tentativa de pagamento retorna `503` e fica
persistida como `failed`; a aplicacao nao simula aprovacao.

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

1. Configurar credenciais reais de sandbox e validar `/trade/create` e
   `/trade/query` com a conta de teste.
2. Publicar uma URL HTTPS para o webhook e confirmar as reentregas da Pagsmile.
3. Adicionar filtros de periodo e graficos ao dashboard.
4. Preparar deploy e um roteiro de demonstracao sem dinheiro real.
