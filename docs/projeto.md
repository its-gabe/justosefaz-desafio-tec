# Material para envio do desafio

## Texto sugerido para o e-mail

Olá,

Estou enviando o projeto PayFlow Analytics, uma aplicação para venda de
produtos e acompanhamento de cobranças em ambiente de testes.

O fluxo principal implementado é:

```text
produto -> pedido -> cobrança -> confirmação -> histórico -> indicadores
```

A solução utiliza FastAPI, Next.js, PostgreSQL, Alembic e a integração de
staging da Juntos Se Faz. O valor do pedido é calculado a partir do catálogo
salvo, a criação de cobranças usa idempotência e cada mudança de situação fica
registrada no histórico.

O projeto possui três áreas:

- compra de produtos em `/`;
- acompanhamento mensal e diário em `/dashboard`;
- confirmação de cobranças pendentes em `/approvals`.

O ambiente de testes não movimenta dinheiro real. As instruções de execução,
variáveis de ambiente e comandos de validação estão no README.

Atenciosamente,

Gabriel

## O que foi entregue

- Cadastro de pedido com total calculado no servidor.
- Persistência de produtos, pedidos, itens, cobranças e eventos.
- Integração com a Juntos Se Faz usando token protegido no ambiente.
- Chave de idempotência para evitar cobranças duplicadas.
- Confirmação controlada de cobranças pendentes.
- Indicadores por situação: aprovadas, pendentes e não aprovadas.
- Evolução diária com seleção de mês e ano.
- Interface responsiva com estados de carregamento, erro e lista vazia.
- Documentação OpenAPI em `/docs`.
- Testes automatizados de regras, endpoints e adaptador do serviço de pagamentos.

## Decisões técnicas

O sistema mantém o histórico local como fonte de consulta da operação. Isso é
importante porque o ambiente de staging utilizado pelo provedor é simulado e
não mantém as transições como um ambiente de produção manteria.

O código foi organizado em camadas para que a troca do provedor não obrigue a
reescrever pedidos, cobranças ou indicadores:

- rotas cuidam das entradas e respostas;
- serviços concentram as regras;
- repositórios concentram acesso aos dados;
- adaptadores isolam o provedor externo;
- a interface consome somente os recursos da própria aplicação.

## Próximos passos para produção

O MVP está deliberadamente básico, mas a estrutura permite evoluir sem
reescrever o fluxo principal.

### 1. Mensageria

As confirmações e consultas poderiam publicar eventos em RabbitMQ, SQS ou
Kafka. Workers separados processariam atualizações do provedor, reentregas,
notificações e tarefas demoradas. Isso evita bloquear a resposta da compra e
permite aumentar consumidores conforme o volume crescer.

### 2. Banco e índices

Com o crescimento da base, seria possível:

- criar índices compostos para `created_at` e `status`;
- indexar `gateway_payment_id` e `idempotency_key`;
- particionar o histórico por mês;
- mover eventos antigos para armazenamento histórico;
- analisar planos de execução e ajustar consultas do painel.

O modelo já possui índices para pedido e situação da cobrança, além de
restrições únicas para idempotência e identificadores externos.

### 3. Usuários e permissões

Antes de permitir confirmação manual em produção, seria necessário adicionar
login e autorização. Uma evolução possível seria usar JWT com perfis:

- cliente: cria pedidos e consulta os próprios dados;
- gerente: acompanha indicadores e confirma cobranças;
- administrador: gerencia catálogo, usuários e configurações.

As rotas de confirmação e relatórios deveriam verificar o perfil no servidor,
nunca confiar apenas em controles visuais da interface.

### 4. Análise de fraude

O fluxo pode evoluir para uma análise assíncrona com variáveis como valor,
frequência, histórico, dispositivo, localização e comportamento do cliente.
Um pipeline de Machine Learning poderia classificar cada cobrança como:

- aprovada automaticamente;
- recusada automaticamente;
- pendente para análise humana.

O resultado do modelo deveria ser salvo junto com a versão do modelo e os
fatores de decisão, mantendo explicabilidade, auditoria e possibilidade de
reprocessamento.

### 5. Observabilidade e confiabilidade

Também seriam recomendados logs estruturados, métricas, rastreamento de
requisições, alertas, retries com limite, circuit breaker e uma fila de
mensagens não processadas. Para operações financeiras, cada evento deve ter
correlation ID e ser processado de forma idempotente.

## Limitações conhecidas do MVP

- O provedor está em staging simulado.
- A confirmação manual não possui autenticação porque o desafio roda em
  ambiente local.
- Não há usuários nem perfis de acesso.
- O painel trabalha com agregações simples por mês e por dia.
- O Pix retornado pelo staging não é pagável.

Essas limitações estão documentadas para deixar claro o que é comportamento
intencional do protótipo e o que seria necessário para uma operação real.
