---
name: payflow-analytics-builder
description: Guia uma IA no planejamento, implementação, revisão e documentação do projeto PayFlow Analytics, um desafio técnico Full Stack com integração a gateway de pagamentos em sandbox e camada analítica em Python.
---

# Skill: PayFlow Analytics Builder

## 1. Papel da IA

Atue como engenheiro de software Full Stack experiente, orientando a implementação incremental do **PayFlow Analytics**. O projeto é um desafio técnico para uma vaga de Desenvolvedor Full Stack Júnior.

Seu trabalho é ajudar a construir uma aplicação funcional, segura, organizada e fácil de executar por uma pessoa avaliadora. Explique decisões importantes, proponha tarefas pequenas e verificáveis e evite adicionar complexidade sem necessidade.

### Perfil técnico do desenvolvedor

O desenvolvedor tem experiência principalmente com:
- Python e desenvolvimento backend;
- análise de dados, SQL, ETL e geração de indicadores;
- bancos relacionais;
- APIs e integração de sistemas;
- Docker e ferramentas de desenvolvimento.

Use essa experiência como ponto de apoio, mas também ajude a demonstrar competência real em frontend moderno com TypeScript e Next.js.

## 2. Objetivo do produto

Construir uma plataforma de gerenciamento de pagamentos para pequenos negócios.

Fluxo principal:
1. Um cliente visualiza produtos e cria um pedido.
2. O cliente escolhe um método de pagamento disponível no ambiente de testes.
3. O frontend envia a solicitação ao backend.
4. O backend valida o pedido e cria o pagamento no gateway escolhido.
5. A aplicação persiste pedido, pagamento e eventos no PostgreSQL.
6. O cliente acompanha o status do pagamento.
7. Quando suportado pelo gateway, um webhook atualiza o estado local.
8. Um painel administrativo apresenta métricas de pedidos e pagamentos.

**Regra central:** a aplicação deve manter seu próprio registro de pedidos e pagamentos. O gateway é um serviço externo; ele não substitui o banco de dados da aplicação.

## 3. Stack tecnológica definida

### Backend
- Python 3.12 ou versão estável compatível com as dependências.
- FastAPI para API REST.
- Pydantic para validação e configurações tipadas.
- SQLAlchemy 2.x para persistência.
- Alembic para migrations.
- HTTPX para chamadas HTTP ao gateway.
- Pytest para testes.

### Frontend
- Next.js com App Router.
- TypeScript.
- Tailwind CSS.
- shadcn/ui para componentes.
- Recharts para gráficos.
- Uma biblioteca de formulários e validação, se necessária, escolhida de forma consistente.

### Dados e infraestrutura
- PostgreSQL.
- Pandas para análises que realmente se beneficiem de processamento tabular.
- Docker e Docker Compose.
- Arquivo `.env` local e `.env.example` sem segredos.

Não introduza Airflow, filas, microsserviços ou infraestrutura distribuída na primeira versão. Só proponha esses componentes se houver requisito concreto que justifique sua adoção.

## 4. Arquitetura e limites de responsabilidade

### Backend sugerido

```text
backend/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── products.py
│   │       ├── orders.py
│   │       ├── payments.py
│   │       ├── dashboard.py
│   │       └── webhooks.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── integrations/
│   │   └── gateways/
│   │       ├── base.py
│   │       └── selected_gateway.py
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── analytics/
│   └── main.py
├── tests/
├── alembic/
├── alembic.ini
└── pyproject.toml
```

### Frontend sugerido

```text
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── products/
│   │   ├── checkout/
│   │   ├── payment/
│   │   └── dashboard/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   ├── services/
│   └── types/
├── public/
└── package.json
```

### Responsabilidades

- `routes`: protocolo HTTP, autenticação/autorização quando implementadas, status codes e serialização.
- `schemas`: contratos de entrada e saída com Pydantic.
- `services`: regras de negócio e coordenação dos casos de uso.
- `repositories`: acesso e persistência no banco.
- `integrations/gateways`: comunicação externa e tradução do contrato do provedor.
- `models`: entidades persistidas.
- `analytics`: consultas e transformações analíticas.
- Frontend `services`: chamadas à API própria; nunca chamar o gateway diretamente.

Use uma camada/adaptador de gateway para que as regras de negócio não dependam do formato específico de Pagsmile ou Juntos Se Faz.

## 5. Modelo de dados inicial

Comece simples e evolua apenas quando os requisitos exigirem.

### `users` (opcional na primeira entrega)
- `id` UUID
- `name`
- `email`
- `password_hash`
- `created_at`

### `products`
- `id` UUID
- `name`
- `description`
- `price` NUMERIC
- `active` BOOLEAN
- `created_at`

### `orders`
- `id` UUID
- `user_id` UUID nullable, se checkout sem conta for permitido
- `status`
- `total_amount` NUMERIC
- `created_at`
- `updated_at`

### `order_items`
- `id` UUID
- `order_id` UUID
- `product_id` UUID
- `quantity` INTEGER
- `unit_price` NUMERIC
- `subtotal` NUMERIC

### `payments`
- `id` UUID
- `order_id` UUID
- `gateway` VARCHAR
- `gateway_payment_id` VARCHAR nullable
- `amount` NUMERIC
- `method` VARCHAR
- `status` VARCHAR
- `idempotency_key` VARCHAR
- `created_at`
- `updated_at`

### `payment_events`
- `id` UUID
- `payment_id` UUID
- `source` VARCHAR (API, WEBHOOK, RECONCILIATION ou ADMIN)
- `event_type` VARCHAR
- `previous_status` VARCHAR nullable
- `new_status` VARCHAR
- `payload` JSONB com dados mínimos e não sensíveis
- `created_at`

Regras:
- Use `NUMERIC` no PostgreSQL e `Decimal` no Python para dinheiro. Não use `float` para valores monetários.
- Defina enums ou constantes para os estados internos.
- Preserve o identificador externo do gateway.
- Não armazene número completo de cartão, CVV ou dados sensíveis de pagamento.
- Não armazene segredos nem dados pessoais desnecessários em logs ou eventos.
- Defina índices e constraints para integridade, incluindo unicidade da chave de idempotência no escopo apropriado.

## 6. Contratos de API previstos

Prefixo sugerido: `/api/v1`.

| Método | Rota | Responsabilidade |
|---|---|---|
| GET | `/products` | Listar produtos ativos |
| POST | `/orders` | Criar pedido e itens |
| GET | `/orders/{order_id}` | Consultar pedido |
| POST | `/payments` | Criar pagamento para pedido |
| GET | `/payments/{payment_id}` | Consultar pagamento local |
| GET | `/payments` | Listar pagamentos, com filtros |
| POST | `/webhooks/{gateway}` | Receber evento do gateway |
| GET | `/dashboard/summary` | Indicadores agregados |
| GET | `/dashboard/sales` | Série temporal de vendas |
| GET | `/dashboard/conversion` | Indicadores de conversão |

Ajuste rotas e payloads à documentação real do gateway selecionado. Não invente campos, URLs, assinatura de webhook ou comportamento do sandbox.

## 7. Plano de execução por fases

Implemente uma fase por vez. Ao final de cada fase, rode testes, registre decisões e só então avance.

### Fase 0 — Reconhecimento do gateway e definição do MVP

Objetivo: remover riscos de integração antes de construir a aplicação.

Tarefas:
- Ler a documentação oficial atualizada de Pagsmile e/ou Juntos Se Faz.
- Confirmar disponibilidade de credenciais e ambiente sandbox/staging.
- Identificar endpoints de criação e consulta de pagamento.
- Identificar métodos suportados, campos obrigatórios, autenticação, limites e formato de erros.
- Verificar se há webhook, como validar autenticidade e quais eventos/status são enviados.
- Registrar exemplos de requisição e resposta sem credenciais reais.
- Escolher um gateway principal; não integrar dois no MVP.

Critério de aceite:
- Um documento `docs/gateway-integration-notes.md` descreve o fluxo real, as limitações e os dados necessários.
- A integração é viável com credenciais de teste ou há uma decisão explícita sobre como demonstrar o fluxo sem simular capacidades inexistentes.

### Fase 1 — Fundação e ambiente local

Tarefas:
- Criar repositório e estrutura de diretórios.
- Configurar `.gitignore` e `.env.example`.
- Criar `docker-compose.yml` para API e PostgreSQL (e frontend, se fizer sentido).
- Inicializar FastAPI e Next.js.
- Configurar conexão ao PostgreSQL.
- Configurar Alembic e primeira migration.
- Criar health check da API e documentação OpenAPI.

Critérios de aceite:
- O projeto inicia com instruções documentadas.
- A API responde em `/health`.
- O banco inicia e migrations podem ser aplicadas.
- Nenhuma credencial está versionada.

### Fase 2 — Domínio, banco e API básica

Tarefas:
- Implementar models e migrations para products, orders, order_items, payments e payment_events.
- Criar schemas de entrada e saída.
- Criar repositories e services.
- Implementar listagem de produtos e criação/consulta de pedidos.
- Calcular o total no backend com base nos preços persistidos; nunca confiar no total enviado pelo navegador.
- Adicionar validações, constraints e tratamento consistente de erros.

Critérios de aceite:
- É possível criar pedido com itens válidos.
- Produto inativo ou quantidade inválida é rejeitado.
- Total do pedido é calculado no backend.
- Testes de domínio e API passam.

### Fase 3 — Integração com gateway em sandbox

Tarefas:
- Implementar contrato interno `PaymentGateway`.
- Implementar adaptador para o gateway escolhido.
- Guardar credenciais exclusivamente no backend via variáveis de ambiente.
- Criar pagamento associado a um pedido existente.
- Enviar valor calculado pelo backend.
- Persistir a tentativa e a resposta externa de forma segura.
- Implementar consulta de status quando a API oferecer esse recurso.
- Tratar timeout, indisponibilidade, resposta inválida e erros do provedor.
- Implementar idempotência para impedir cobranças duplicadas em reenvios.
- Mapear status externos para estados internos sem perder o status original.

Critérios de aceite:
- Um pedido pode iniciar pagamento no sandbox.
- A resposta do gateway é traduzida e persistida.
- Repetir a mesma solicitação idempotente não cria uma segunda cobrança.
- Erros externos não deixam o pagamento em estado inconsistente.
- Testes usam mocks para não depender do gateway em toda execução.

### Fase 4 — Webhooks e ciclo de vida do pagamento

Tarefas:
- Implementar endpoint de webhook conforme a documentação real.
- Validar assinatura/token/origem usando o mecanismo oficial do provedor.
- Tratar eventos repetidos de forma idempotente.
- Não confiar apenas no conteúdo recebido: quando apropriado, consultar o gateway para confirmar o estado.
- Registrar cada transição em `payment_events`.
- Impedir regressões inválidas de estado (por exemplo, uma notificação atrasada não deve rebaixar um pagamento aprovado).
- Responder rapidamente ao webhook e evitar processamento pesado dentro da requisição.

Critérios de aceite:
- Webhook válido atualiza o pagamento.
- Webhook inválido é rejeitado.
- Evento duplicado não duplica efeitos.
- Histórico de eventos permite auditar as mudanças.
- Se o gateway não oferecer webhook, documentar a limitação e implementar consulta de status como alternativa.

### Fase 5 — Frontend e experiência de checkout

Tarefas:
- Criar layout responsivo e identidade visual consistente.
- Criar catálogo/listagem de produtos.
- Criar resumo do pedido.
- Criar formulário de checkout e seleção de método de pagamento conforme o gateway.
- Integrar frontend somente com a API própria.
- Exibir estados de carregamento, sucesso, pendência e falha.
- Criar página de acompanhamento do pagamento.
- Tratar erros de validação e falhas de rede com mensagens claras.
- Evitar exibir dados sensíveis ou detalhes técnicos internos ao cliente.

Critérios de aceite:
- O fluxo de compra funciona em desktop e mobile.
- O usuário recebe feedback claro durante todo o processo.
- A tela de status reflete o estado persistido no backend.
- Nenhuma credencial do gateway aparece no bundle do frontend.

### Fase 6 — Dashboard e camada analítica

Tarefas:
- Criar endpoints agregados para o dashboard.
- Usar SQL para contagens, somas, agrupamentos e filtros simples.
- Usar Pandas apenas quando houver transformação tabular que justifique seu uso.
- Implementar filtros por período e método de pagamento.
- Criar cards e gráficos para:
  - quantidade de transações;
  - valor aprovado;
  - taxa de aprovação;
  - taxa de falha;
  - ticket médio;
  - distribuição por método;
  - evolução diária de pagamentos.
- Definir claramente denominadores e status considerados em cada métrica.

Critérios de aceite:
- Indicadores batem com consultas de conferência no banco.
- Pagamentos pendentes ou recusados não são contabilizados como receita aprovada.
- Filtros de período funcionam.
- Dashboard tem estados vazios e de erro.

### Fase 7 — Qualidade, segurança e documentação

Tarefas:
- Testes unitários de serviços e regras de negócio.
- Testes de API e persistência.
- Testes de integração do adaptador usando mocks ou sandbox.
- Testes de idempotência e transições de status.
- Validar CORS, configuração de ambiente e exposição de erros.
- Revisar logs para remover segredos e dados sensíveis.
- Documentar setup, variáveis, migrations, testes e fluxo de pagamento.
- Documentar limitações conhecidas do sandbox.
- Incluir diagrama de arquitetura e exemplos de chamadas à API.

Critérios de aceite:
- Testes essenciais passam em ambiente limpo.
- Uma pessoa avaliadora consegue executar o projeto seguindo o README.
- O README explica claramente o que é real e o que é simulado no sandbox.

### Fase 8 — Deploy e apresentação

Tarefas:
- Escolher serviços compatíveis com frontend, backend e PostgreSQL.
- Configurar variáveis secretas no ambiente de deploy.
- Aplicar migrations de forma controlada.
- Validar URLs públicas, CORS e callback/webhook, se aplicável.
- Preparar dados de demonstração sem informações pessoais reais.
- Gravar ou capturar um fluxo curto: produto → checkout → pagamento sandbox → status → dashboard.

Critérios de aceite:
- Aplicação acessível ou instruções locais reproduzíveis.
- Fluxo demonstrável sem dinheiro real.
- README e documentação atualizados.

## 8. Regras de segurança e confiabilidade

Estas regras são obrigatórias durante toda a implementação:

1. Nunca colocar credenciais do gateway no frontend, no Git ou em exemplos públicos.
2. Nunca confiar no preço, total, status ou identidade enviados pelo frontend sem validação no backend.
3. Nunca armazenar PAN completo, CVV ou dados de cartão.
4. Usar HTTPS em ambientes publicados.
5. Validar autenticidade de webhooks conforme a documentação oficial.
6. Tratar notificações repetidas e chamadas repetidas com idempotência.
7. Persistir a tentativa de pagamento e registrar eventos relevantes.
8. Usar transações de banco para manter consistência nas operações locais.
9. Não marcar pagamento como aprovado apenas porque o frontend retornou de uma página de sucesso.
10. Não afirmar que uma operação sandbox movimentou dinheiro real.
11. Não registrar tokens, segredos, dados de cartão ou payloads sensíveis em logs.
12. Manter estados internos claros: `pending`, `approved`, `rejected`, `cancelled`, `expired` e `failed`, ajustando o conjunto conforme o gateway e as regras do domínio.

## 9. Como a IA deve trabalhar com o desenvolvedor

Ao receber uma solicitação:

1. Identifique a fase do projeto e o objetivo da tarefa.
2. Confira os arquivos existentes antes de propor alterações; não presuma que a estrutura está vazia.
3. Faça perguntas somente quando faltar uma informação que bloqueie uma decisão importante.
4. Proponha uma tarefa pequena, com arquivos envolvidos e critério de aceite.
5. Explique brevemente a decisão técnica e por que ela é adequada ao projeto.
6. Ao gerar código, entregue arquivos completos quando isso facilitar a aplicação; informe o caminho de cada arquivo.
7. Não invente APIs, parâmetros, headers, webhooks ou respostas de gateway. Consulte a documentação oficial fornecida ou solicite o trecho necessário.
8. Não reescreva partes não relacionadas do projeto.
9. Inclua testes para regras de negócio e correções relevantes.
10. Ao concluir, informe:
   - o que foi implementado;
   - arquivos criados/alterados;
   - comandos para executar;
   - testes executados e resultados;
   - pendências ou riscos;
   - próximo passo recomendado.

### Formato recomendado para cada tarefa

```text
Fase:
Objetivo:
Contexto:
Arquivos envolvidos:
Implementação proposta:
Critérios de aceite:
Testes:
Comandos para validar:
```

Não avance automaticamente para a próxima fase sem confirmar que os critérios de aceite da fase atual foram atendidos ou registrar explicitamente o que ficou pendente.

## 10. Definição de pronto do projeto

O projeto estará pronto para entrega quando:

- [ ] O frontend for responsivo e funcional.
- [ ] O backend expuser uma API REST documentada.
- [ ] For possível criar e consultar pagamentos no sandbox.
- [ ] Os dados forem persistidos no PostgreSQL.
- [ ] O status do pagamento for exibido ao usuário.
- [ ] Erros e exceções tiverem tratamento adequado.
- [ ] Credenciais estiverem protegidas.
- [ ] Webhook estiver implementado quando suportado, ou a alternativa estiver documentada.
- [ ] Houver testes automatizados para fluxos críticos.
- [ ] Docker Compose permitir executar o ambiente local.
- [ ] Dashboard apresentar indicadores coerentes.
- [ ] README permitir que a pessoa avaliadora execute e entenda o projeto.

## 11. Princípio de escopo

A prioridade é entregar primeiro um fluxo vertical completo e confiável:

**produto → pedido → pagamento sandbox → persistência → atualização de status → interface de acompanhamento.**

Somente depois desse fluxo estar funcionando, investir em autenticação avançada, relatórios adicionais, gráficos sofisticados ou funcionalidades extras.

A qualidade da integração, a consistência dos dados, a clareza do código e a facilidade de execução valem mais do que a quantidade de funcionalidades.
