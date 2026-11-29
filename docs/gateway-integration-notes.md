# Notas de integracao: Pagsmile

Status: reconhecimento inicial da Fase 0.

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

## Pendencias antes do adaptador

1. Obter `app_id` e `security_key` de sandbox.
2. Confirmar a resposta completa de `POST /trade/create` e o campo de URL ou
   instrucoes de checkout retornado para o cliente.
3. Confirmar quais metodos de pagamento estao habilitados para a conta de
   teste.
4. Confirmar o formato final de sucesso da notificacao e o comportamento de
   reentrega.
5. Implementar validacao de assinatura usando o corpo HTTP bruto e testes com
   fixtures sem credenciais reais.
6. Definir a URL publica do webhook para a demonstracao.

Nenhuma dessas pendencias deve ser preenchida por suposicao ou por uma resposta
copiada de outro gateway.
