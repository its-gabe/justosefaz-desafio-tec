# Notas de integracao: Juntos Se Faz

Status: adaptador implementado; validacao externa feita contra o staging com
token local.

O gateway principal do MVP e a Juntos Se Faz porque o acesso ao staging e
direto, a autenticacao usa um Bearer token e a documentacao publica descreve
os endpoints de criacao e consulta.

## Referencia oficial

- [Gateway API staging](https://www.juntosefaz.com.br/gateway/docs)

## Fatos confirmados

- Base URL: `https://www.juntosefaz.com.br/gateway/api/v1`.
- O staging usa `Authorization: Bearer SEU_TOKEN`.
- As chamadas usam JSON e `POST` para criacao.
- `POST /payments` cria uma resposta simulada.
- `GET /payments/:id` consulta uma resposta por identificador.
- `GET /payments?reference=...` permite reconciliar por referencia.
- Os status documentados sao `pending`, `approved`, `declined` e `failed`.
- O staging nao persiste recursos no provedor.
- O `pix_code` retornado e explicitamente nao pagavel.

## Contrato usado pelo adaptador

O backend envia para `POST /payments` somente dados do pedido local:

```json
{
  "amount": 49.90,
  "currency": "BRL",
  "description": "Pedido PayFlow local-order-uuid",
  "reference": "local-payment-uuid",
  "customer_id": "payflow-local-order-uuid",
  "method": "pix",
  "name": "Cliente",
  "email": "cliente@example.com"
}
```

O valor monetario e calculado no backend a partir de `Order.total_amount`; o
frontend nunca envia o total para o gateway. A resposta externa e reduzida a
identificador, status, URL quando existir e campos seguros como `pix_code`.

O contrato interno esta em
`backend/app/integrations/gateways/base.py`; a implementacao Juntos Se Faz esta
em `backend/app/integrations/gateways/juntosefaz.py`.

## Decisoes

- Manter as credenciais exclusivamente no backend por variaveis de ambiente.
- Usar o endpoint `payments` para manter o fluxo simples e compativel com o
  staging.
- Persistir o identificador local e o identificador externo do gateway.
- Mapear status externos para estados internos:

  | Juntos Se Faz | Interno |
  | --- | --- |
  | `PENDING` | `pending` |
  | `APPROVED` | `approved` |
  | `DECLINED`, `REJECTED` | `rejected` |
  | `FAILED` | `failed` |
  | `CANCELLED`, `CANCELED` | `cancelled` |
  | `EXPIRED` | `expired` |

- Tratar status ainda nao mapeado como erro de integracao.

## Atualizacao de status

O staging documentado apresenta um recurso chamado `webhooks`, mas ele e
descrito como uma resposta simulada e nao como uma entrega externa assinada.
Por isso, o MVP usa consulta (`GET /payments/:id` ou por referencia) para
reconciliacao e nao expõe um endpoint de webhook Juntos Se Faz sem um contrato
de notificacao confirmado.

## Validacao

Os testes automatizados usam mocks e nao movimentam dinheiro. Uma chamada
staging real deve usar somente dados ficticios, pois o provedor informa que as
operacoes sao simuladas, nao persistem e o Pix retornado nao pode ser pago.

Nenhuma dessas pendencias deve ser preenchida por suposicao ou por uma resposta
copiada de outro gateway. Os testes automatizados usam mocks e nao movimentam
dinheiro.
