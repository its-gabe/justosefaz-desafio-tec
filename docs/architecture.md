# Arquitetura do MVP

## Objetivo

Entregar primeiro um fluxo vertical pequeno e confiavel, sem acoplar regras de
negocio ao contrato do gateway:

```text
frontend -> API propria -> services -> repositories -> PostgreSQL
                         |
                         +-> gateway adapter -> Juntos Se Faz staging
```

O frontend nunca conhece credenciais nem chama o gateway diretamente.

## Limites

- `api/routes`: HTTP, status codes e serializacao.
- `schemas`: contratos de entrada e saida.
- `services`: casos de uso e regras de negocio.
- `repositories`: leitura e escrita no banco.
- `models`: entidades persistidas.
- `integrations/gateways`: adaptacao do contrato externo para o contrato
  interno `PaymentGateway`.
- `analytics`: consultas agregadas e transformacoes que realmente precisarem de
  processamento tabular.

## Sequencia do MVP

1. Listar produtos ativos.
2. Criar pedido e calcular o total usando precos persistidos.
3. Criar uma tentativa de pagamento com chave de idempotencia.
4. Enviar o pagamento para o gateway em sandbox.
5. Persistir o identificador e o status externo sem dados sensiveis.
6. Atualizar o status por consulta, porque o staging documentado e simulado e
   nao descreve uma entrega externa de webhook para pagamentos.
7. Exibir o status local no frontend.

## Dados

O modelo inicial tem `products`, `orders`, `order_items`, `payments` e
`payment_events`. Valores monetarios usam `NUMERIC` no PostgreSQL e `Decimal` no
Python. O estado local e a fonte de verdade da aplicacao; o gateway e uma
dependencia externa.

As chaves de idempotencia de pagamento e as chaves derivadas do corpo bruto do
webhook sao unicas no banco. Isso evita criar cobrancas duplicadas ou aplicar
duas vezes a mesma notificacao.
