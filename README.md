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
- Gateway principal escolhido para o MVP: Juntos Se Faz, em ambiente staging.
- Fases 1 a 5 iniciadas: dominio persistido, API de pedidos e pagamentos,
  adaptador Juntos Se Faz e checkout responsivo.
- Nenhuma credencial de gateway deve ser versionada.

O adaptador usa a API REST staging documentada da Juntos Se Faz
(`/payments` e consulta por referencia). O ambiente e simulado e nao persiste
recursos no provedor; a aplicacao persiste pedidos, pagamentos e eventos no
PostgreSQL. As decisoes e limitacoes estao em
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

#### Usar o PostgreSQL instalado no Windows

O backend ja esta preparado para usar PostgreSQL por `DATABASE_URL`. O arquivo
`.env` local foi preparado com a conexao para o usuario `postgres`; substitua
`REPLACE_WITH_YOUR_POSTGRES_PASSWORD` pela senha definida na instalacao do
PostgreSQL. Se a senha tiver caracteres reservados em uma URL, como `@`, `:`,
`/` ou `#`, aplique URL-encoding nela.

Essa configuracao usa o banco padrao `postgres` e a porta `5432`. Caso o
servico esteja usando outra porta ou outro banco, ajuste a URL:

```text
DATABASE_URL=postgresql+asyncpg://postgres:SENHA@127.0.0.1:5432/postgres
```

Depois, instale as dependencias e aplique a migration:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Git Bash: source .venv/Scripts/activate
pip install -e ".[dev]"
python -m alembic upgrade head
uvicorn app.main:app --reload
```

A migration cria as tabelas e insere os tres produtos de demonstracao. Para
confirmar a persistencia, acesse `http://localhost:8000/api/v1/products` e
depois crie um pedido pela interface ou pela documentacao em
`http://localhost:8000/docs`.

Frontend, em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

O banco local ainda precisa estar disponivel para as etapas de persistencia.

### Configurar a Juntos Se Faz

Crie uma conta em [Minha conta](https://www.juntosefaz.com.br/gateway/conta),
ative o acesso ao staging e copie o token de acesso. Preencha as credenciais
somente no arquivo `.env` local:

```dotenv
JUNTOSEFAZ_BASE_URL=https://www.juntosefaz.com.br/gateway/api/v1
JUNTOSEFAZ_API_TOKEN=seu_token_de_staging
```

O staging aceita `Authorization: Bearer SEU_TOKEN` e opera somente com dados
ficticios. A API documenta que os recursos nao sao persistidos no provedor e
que o codigo Pix retornado nao pode ser pago. Por isso, a consulta do status
no MVP e uma reconciliacao da resposta staging, enquanto a fonte de verdade
continua sendo o banco da aplicacao.

Referencia: [Juntos Se Faz - documentacao do Gateway](https://www.juntosefaz.com.br/gateway/docs)

### Endpoints principais

- `GET /api/v1/products`: catalogo ativo.
- `POST /api/v1/orders`: cria pedido e calcula o total no backend.
- `GET /api/v1/orders/{order_id}`: consulta pedido.
- `POST /api/v1/payments`: cria tentativa Juntos Se Faz. Envie
  `Idempotency-Key` no header.
- `GET /api/v1/payments/{payment_id}`: consulta pagamento local.
- `POST /api/v1/payments/{payment_id}/sync`: consulta o status no gateway.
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

1. Confirmar uma chamada `POST /payments` com o token de staging.
2. Validar a reconciliacao por `GET /payments/{id}` e por referencia.
3. Adicionar filtros de periodo e graficos ao dashboard.
4. Preparar deploy e um roteiro de demonstracao sem dinheiro real.
