## Requisitos do desafio e atendimento

O enunciado solicita uma aplicação Full Stack que tenha uma funcionalidade de
pagamento integrada a pelo menos um gateway indicado, em ambiente de
testes, sem movimentação de dinheiro real.

### Diferenciais aplicados

- testes automatizados de regras, rotas e adaptador externo;
- Docker Compose para reproduzir a aplicação;
- documentação OpenAPI;
- histórico de eventos e proteção contra cobranças duplicadas;
- indicadores por situação, mês e dia;
- separação entre compra, confirmação e análise;
- organização por branches para desenvolvimento, validação e versão estável.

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

## Organização do desenvolvimento

O repositório também foi organizado para se aproximar de um fluxo de trabalho
real:

- `dev/testes`: ambiente de desenvolvimento e integração das alterações;
- `feature/*`: branches curtas para funcionalidades ou correções específicas;
- `main`: versão estável, destinada a representar o ambiente de produção.

Essa separação permite validar uma mudança no ambiente de desenvolvimento antes
de levá-la para a versão estável. Em um cenário de produção, cada branch
principal poderia estar ligada a um ambiente próprio por meio de CI/CD, com
configurações, banco de dados e credenciais separados.

## Desenvolvimento assistido por IA e validação humana

O desenvolvimento desta solução foi realizado com apoio de Inteligência
Artificial como ferramenta de pair programming. A IA contribuiu com a maior parte da implementação, incluindo a integração com a API da Juntos Se Faz, organização das camadas, criação de rotas, modelos e telas.

O trabalho humano foi especialmente importante para:

- conhecimento de conceitos, arquiteturas, tecnologias necessárias, visão de   mercado, experiência de mercado;
- avaliar o projeto pela perspectiva de quem utilizaria a aplicação;
- executar o fluxo completo de compra, cobrança e confirmação;
- realizar QA e identificar problemas de funcionamento;
- encontrar inconsistências visuais e problemas de
  experiência de uso;
- ajustar a navegação, os estados de carregamento, erros e telas vazias;
- decidir pela troca da integração inicialmente considerada para a Juntos Se
  Faz, após comparar acesso, documentação e ambiente de testes;
- revisar a arquitetura para manter a aplicação organizada e preparada para
  futuras mudanças;
- analisar possibilidades de escala, segurança e manutenção;
- validar o comportamento com PostgreSQL, Docker, Swagger e testes
  automatizados.

Durante o desenvolvimento, a preocupação não foi deixar a aplicação limitada a
uma única branch ou a um protótipo difícil de evoluir. Por isso, foram
considerados:

- separação entre ambiente de desenvolvimento/testes e versão estável;
- branch `dev/testes` para integração e validação das alterações;
- branch `main` como referência para produção;
- branches `feature/*` para mudanças isoladas;
- testes automatizados para regras de negócio, endpoints e integração externa;
- persistência de eventos para acompanhar as mudanças de situação;
- separação entre a aplicação e o adaptador do provedor de pagamentos;
- possibilidade futura de mensageria, autenticação com perfis, otimização de
  índices e análise de fraude com Machine Learning.

A IA acelerou a implementação e ajudou a explorar alternativas, mas as decisões
de produto, os testes manuais, a identificação de problemas de UX, a revisão
arquitetural e a definição dos próximos caminhos foram conduzidos com
validação humana. O resultado buscou equilibrar velocidade de desenvolvimento
com qualidade, clareza para o usuário e possibilidade de evolução.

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
