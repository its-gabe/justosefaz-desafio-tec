# PayFlow Analytics

Aplicacao para venda de produtos e acompanhamento de cobrancas para pequenos
negocios.

O fluxo principal e:

```text
produto -> pedido -> cobranca -> confirmacao -> historico -> indicadores
```

O projeto utiliza a integracao de testes da Juntos Se Faz. Nenhuma cobranca
movimenta dinheiro real. O ambiente de testes do provedor e simulado; por isso,
o historico da aplicacao e a referencia para acompanhar pedidos, cobrancas e
situacoes.

Para conhecer o contexto do produto, as decisoes de arquitetura, as limitacoes
atuais e as possibilidades de evolucao, consulte:

[`docs/projeto.md`](docs/projeto.md)

## Requisitos do desafio

O desafio solicita uma aplicação Full Stack com uma funcionalidade de
pagamento integrada a pelo menos um gateway indicado, executada em ambiente de
testes e sem movimentação de dinheiro real.

Este projeto atende aos requisitos com:

- interface responsiva para iniciar uma compra e acompanhar a cobrança;
- API para produtos, pedidos, cobranças e indicadores;
- integração com a Juntos Se Faz em ambiente de testes;
- criação, consulta e confirmação de cobranças;
- persistência em banco de dados;
- validação de dados e tratamento de erros;
- credenciais protegidas em variáveis de ambiente;
- histórico de situações;
- testes automatizados;
- Docker Compose;
- documentação interativa da API;
- organização em camadas e separação de ambientes por branches.

O detalhamento do enunciado, das decisões tomadas e das limitações está em
[`docs/projeto.md`](docs/projeto.md).

## Funcionalidades

- Catalogo de produtos e criacao de pedidos.
- Calculo do total a partir dos valores salvos.
- Criacao de cobrancas com protecao contra duplicidade.
- Confirmacao de cobrancas pendentes.
- Historico de situacoes e consultas.
- Painel mensal com totais por situacao.
- Grafico diario de cobrancas aprovadas, pendentes e nao aprovadas.
- Documentacao interativa em `/docs`.

## Tecnologias

- Python, FastAPI, SQLAlchemy, Alembic e HTTPX.
- Next.js, TypeScript, Tailwind CSS e Recharts.
- PostgreSQL.
- Docker Compose.
- Pytest e Ruff.

## Estrutura do projeto

```text
.
├── backend/
│   ├── app/
│   │   ├── api/              # rotas HTTP e dependencias
│   │   ├── core/             # configuracao e banco
│   │   ├── integrations/     # adaptadores dos servicos externos
│   │   ├── models/           # tabelas e entidades
│   │   ├── repositories/      # consultas persistentes
│   │   ├── schemas/          # formatos de entrada e saida
│   │   ├── services/         # regras de negocio
│   │   └── main.py           # criacao da aplicacao
│   ├── alembic/              # historico de alteracoes do banco
│   └── tests/                # testes automatizados
├── frontend/
│   └── src/
│       ├── app/
│       │   ├── page.tsx              # compra de produtos
│       │   ├── dashboard/page.tsx    # indicadores
│       │   └── approvals/page.tsx    # confirmacao de cobrancas
│       └── lib/api.ts                # comunicacao com a aplicacao
├── docs/
│   ├── architecture.md
│   ├── projeto.md
│   └── gateway-integration-notes.md
├── architecture.drawio       # diagrama visual da arquitetura
├── docker-compose.yml
├── .env.example
└── README.md
```

O diagrama visual em [`architecture.drawio`](architecture.drawio) mostra o
fluxo entre a pessoa usuaria, a aplicacao web, as regras de negocio, o banco
de dados e o servico de pagamentos.

## Como executar

### Docker Compose

1. Copie `.env.example` para `.env`.
2. Informe o token de testes da Juntos Se Faz em `JUNTOSEFAZ_API_TOKEN`.
3. Execute:

```bash
docker compose up --build
```

Acesse:

- Aplicacao: <http://localhost:3000>
- Painel: <http://localhost:3000/dashboard>
- Aprovacoes: <http://localhost:3000/approvals>
- Documentacao da API: <http://localhost:8000/docs>

O servico cria as tabelas e os produtos iniciais automaticamente.

### Execucao sem Docker

Configure `DATABASE_URL` com o PostgreSQL local. Nesta instalacao do Windows,
o servico utiliza a porta `5433`:

```dotenv
DATABASE_URL=postgresql+asyncpg://postgres:SENHA@127.0.0.1:5433/postgres
```

Se a senha possuir caracteres especiais, aplique URL encoding.

Depois execute:

```bash
cd backend
python -m venv .venv
python -m pip install -e ".[dev]"
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

## Configuracao da Juntos Se Faz

Crie uma conta em [Minha conta](https://www.juntosefaz.com.br/gateway/conta),
ative o acesso de testes e informe o token somente no `.env`:

```dotenv
JUNTOSEFAZ_BASE_URL=https://www.juntosefaz.com.br/gateway/api/v1
JUNTOSEFAZ_API_TOKEN=seu_token_de_staging
```

O token nunca deve ser colocado no codigo, no frontend, em commits ou em
capturas de tela.

## Principais recursos da API

- `GET /api/v1/products`: lista produtos disponiveis.
- `POST /api/v1/orders`: cria um pedido.
- `GET /api/v1/orders/{order_id}`: consulta um pedido.
- `POST /api/v1/payments`: cria uma cobranca.
- `GET /api/v1/payments`: lista cobrancas.
- `POST /api/v1/payments/{payment_id}/approve`: confirma uma cobranca de teste.
- `POST /api/v1/payments/{payment_id}/sync`: atualiza a situacao.
- `GET /api/v1/dashboard/summary`: retorna o resumo da operacao.
- `GET /api/v1/dashboard/analytics?year=2026&month=11`: retorna os indicadores
do mes e a distribuicao diaria.

## Testes e validacao

Backend:

```bash
cd backend
python -m pytest
python -m ruff check .
```

Frontend:

```bash
cd frontend
npm run build
```

As credenciais e arquivos locais nao devem ser versionados. O arquivo
`.env.example` contem apenas valores de exemplo para orientar a configuracao.
