# Notas de integracao: Pagsmile

Status: adaptador implementado; validacao externa pendente de credenciais de
sandbox e URL publica para notificacoes.

O gateway principal do MVP sera a Pagsmile porque a documentacao publica
apresenta ambiente de testes, fluxo de payin e consulta de transacao. A
implementacao deve confirmar todos os detalhes com as credenciais de sandbox
antes de liberar o fluxo.

## Referencias oficiais

- [Ambientes](https://docs.pagsmile.com/reference/payin/environments)
- [Payin API](https://docs.pagsmile.com/reference/payin)
- [Checkout page: create](https://docs.pagsmile.com/reference/payin/checkout-page/general)
- [Direct payin](https://docs.pagsmile.com/reference/payin/submit-a-payin)
- [Payin detail](https://docs.pagsmile.com/reference/payin/payin-detail)
- [Payin status](https://docs.pagsmile.com/reference/payin/data/payin-status)
- [Notification security](https://docs.pagsmile.com/reference/payin/notification/security)

## Fatos confirmados na documentacao

- Sandbox: `https://gateway-test.pagsmile.com/`.
- Producao: `https://gateway.pagsmile.com/`.
- As chamadas de payin usam `POST` e JSON.
- O checkout page usa `POST /trade/create`.
- O payin direto usa `POST /trade/pay`.
- A consulta de uma transacao usa `POST /trade/query`.
- A autenticacao documentada usa `Basic Base64(app_id:security_key)`.
- Notificacoes sao enviadas para o `notify_url`.
- Notificacoes carregam o header `Pagsmile-Signature`. A verificacao usa o
  corpo bruto da requisicao e HMAC SHA-256 com a chave secreta do merchant.
- A Pagsmile documenta, entre outros, os status `INITIAL`, `PROCESSING`,
  `SUCCESS`, `REFUSED`, `CANCEL` e `EXPIRED`.

## Contrato usado pelo adaptador

O backend envia para `POST /trade/create` somente dados do pedido local e os
campos documentados pela Pagsmile:

```json
{
  "app_id": "configured-on-server",
  "out_trade_no": "local-payment-uuid",
  "notify_url": "https://public-api.example/api/v1/webhooks/pagsmile",
  "timestamp": "yyyy-MM-dd HH:mm:ss",
  "subject": "Pedido PayFlow local-order-uuid",
  "order_amount": "49.90",
  "order_currency": "BRL",
  "content": "Pagamento do pedido local-order-uuid",
  "buyer_id": "payflow-local-order-uuid",
  "trade_type": "WEB",
  "return_url": "https://frontend.example",
  "method": "PIX"
}
```

`method` e o objeto `customer` sao enviados somente quando preenchidos pelo
checkout. O valor monetario e formatado no backend a partir de
`Order.total_amount`; o frontend nunca envia o total para a Pagsmile.

Em sucesso, o adaptador exige `code=10000` e `trade_no`. Guarda localmente
somente a referencia externa, o status, a URL de checkout e um subconjunto
seguro da resposta. A consulta usa `POST /trade/query` com `trade_no` e
atualiza o registro local sem permitir regressao de um pagamento aprovado.

O contrato interno esta em
`backend/app/integrations/gateways/base.py`; a implementacao Pagsmile esta em
`backend/app/integrations/gateways/pagsmile.py`.

## Decisoes do MVP

- Manter as credenciais exclusivamente no backend por variaveis de ambiente.
- Comecar pelo fluxo de checkout documentado, evitando coletar dados de cartao
  na aplicacao.
- Persistir o identificador local e o identificador externo do gateway.
- Mapear status externos para estados internos:

  | Pagsmile | Interno |
  | --- | --- |
  | `INITIAL`, `PROCESSING` | `pending` |
  | `SUCCESS` | `approved` |
  | `REFUSED`, `REFUSE_FAILED` | `rejected` |
  | `CANCEL` | `cancelled` |
  | `EXPIRED` | `expired` |

- Tratar status ainda nao mapeado como erro de integracao, sem marcar o
  pagamento como aprovado.

## Webhook e seguranca

O endpoint `POST /api/v1/webhooks/pagsmile`:

1. valida o header `Pagsmile-Signature` antes de interpretar o JSON;
2. usa o corpo HTTP bruto no HMAC-SHA256 com `PAGSMILE_WEBHOOK_SECRET` (ou a
   security key como fallback);
3. valida `t` e `v2`, com tolerancia configuravel;
4. localiza o pagamento por `trade_no` ou `out_trade_no`;
5. registra o evento por hash do corpo e ignora reentregas;
6. aplica somente transicoes permitidas.

O payload armazenado em `payment_events` e filtrado para nao guardar dados
desnecessarios do cliente ou do provedor.

## Pendencias para validacao externa

1. Obter `app_id` e `security_key` de sandbox.
2. Confirmar quais metodos de pagamento estao habilitados para a conta de
   teste.
3. Confirmar o formato final de sucesso da notificacao e o comportamento de
   reentrega com uma transacao de teste.
4. Definir uma URL HTTPS publica para o webhook da demonstracao.

Nenhuma dessas pendencias deve ser preenchida por suposicao ou por uma resposta
copiada de outro gateway. Os testes automatizados usam mocks e nao movimentam
dinheiro.
