# Atividade Individual 2 — Mensageria (Rota Vital)

Aluno: Caio Martins Oliveira · ADS · CESAR School · Infraestrutura de Software 2026.2

Fila compatível com o Amazon SQS, um produtor e dois consumidores, gerando a guia de transporte de cada requisição do Rota Vital.

- Vídeo (até 3 min): https://youtu.be/R2WvK51TdJ4

## Caminho escolhido

**Caminho A: ElasticMQ local (Docker)**, sem conta em provedor. O código usa `boto3` apontando para `http://localhost:9324`; para usar o SQS real bastaria trocar o endereço e as credenciais.

## Como rodar

Pré-requisitos: Docker, AWS CLI v2 e Python 3 com `boto3` (`pip install -r requirements.txt`).

Terminal 1 — fila (deixar rodando):
```bash
docker run --rm -p 9324:9324 softwaremill/elasticmq-native
```

Terminal 2 — criar a fila com visibility timeout de 15 s:
```bash
export AWS_ACCESS_KEY_ID=x AWS_SECRET_ACCESS_KEY=x AWS_DEFAULT_REGION=us-east-1
aws sqs create-queue --queue-name guias --attributes VisibilityTimeout=15 --endpoint-url http://localhost:9324
```

Um consumidor, depois o produtor:
```bash
python3 consumidor.py      # terminal 2
python3 produtor.py        # terminal 3
```

Dois consumidores: abrir dois terminais com `python3 consumidor.py` e rodar o produtor de novo.

Opcionais deste repositório:
- `criar_fila_com_dlq.sh`: cria `guias` com fila de mensagens mortas (3 tentativas).
- `consumidor_idempotente.py`: ignora pedidos repetidos (pergunta 3).

## Evidências (pasta `evidencias/`)

Saídas em texto (cada arquivo traz no topo a data/hora e os comandos usados):

| Arquivo | O que mostra |
|---|---|
| [01-fila-criada.txt](evidencias/01-fila-criada.txt) | ElasticMQ no ar (`docker ps`) |
| [01-fila-criada.txt](evidencias/01-fila-criada.txt) | Fila criada com VisibilityTimeout=15 (`get-queue-attributes`) |
| [02-um-consumidor.txt](evidencias/02-um-consumidor.txt) (seção "Saída do produtor") | Produtor: "21 mensagens enviadas" |
| [02-um-consumidor.txt](evidencias/02-um-consumidor.txt) | Um consumidor: 20 guias geradas |
| [02-um-consumidor.txt](evidencias/02-um-consumidor.txt) | Mensagem inválida voltando com ApproximateReceiveCount aumentando |
| [03-dois-consumidores.txt](evidencias/03-dois-consumidores.txt) | Dois consumidores (PIDs diferentes) dividindo as mensagens |
| [04-dlq.txt](evidencias/04-dlq.txt) | Opcional: mensagem inválida indo para `guias-dlq` depois de 3 tentativas |

Prints de tela (minha execução manual, no meu terminal):

| Arquivo | O que mostra |
|---|---|
| [print-01-elasticmq.png](evidencias/print-01-elasticmq.png) | ElasticMQ no ar na porta 9324 |
| [print-02-fila-criada.png](evidencias/print-02-fila-criada.png) | Fila `guias` criada com VisibilityTimeout=15 |
| [print-03-produtor-consumidor.png](evidencias/print-03-produtor-consumidor.png) | Produtor ("21 mensagens enviadas") e um consumidor gerando as 20 guias |
| [print-04-invalida-voltando.png](evidencias/print-04-invalida-voltando.png) | Mensagem inválida voltando com ApproximateReceiveCount aumentando |
| [print-05-dois-consumidores.png](evidencias/print-05-dois-consumidores.png) | Dois consumidores (PIDs diferentes) dividindo as guias |
| [print-06-dlq.png](evidencias/print-06-dlq.png) | Fila com DLQ: mensagem inválida recebida 3 vezes e depois presente em `guias-dlq` |

Observação: as saídas em texto desta pasta foram geradas por uma execução automatizada feita pelo Claude Code no VSCode (declarado em "Uso de IA"). Os prints e o vídeo são da minha execução manual, feita depois.

## Resultado observado

Execução de 01/12/2026, por volta das 10h (horários no formato HH:MM:SS das evidências):

- Um consumidor (PID 27930): 20 guias geradas (G-R-001 a G-R-020, em ordem), todas às 10:00:12. A mensagem inválida falhou às 10:00:12, 10:00:27, 10:00:42 e 10:00:57, ou seja, voltou a cada 15 s, com ApproximateReceiveCount 1, 2, 3 e 4. ([02-um-consumidor.txt](evidencias/02-um-consumidor.txt))
- Dois consumidores: PID 28097 processou 10 mensagens (só as pares, R-002 a R-020) e PID 28098 processou 10 (só as ímpares, R-001 a R-019). Total de 20, sem repetição nem falta. Cada PID imprimiu a sua parte em ordem crescente, mas a sequência ficou dividida entre os dois processos, tudo no mesmo segundo (10:01:27). Não dá para afirmar que a ordem global 001→020 foi mantida. A mensagem inválida do experimento 1 ainda estava na fila, então havia duas inválidas: a nova (contagem 1→4) e a antiga (contagem 6→9), as duas voltando a cada 15 s e pegas ora por um PID, ora pelo outro. ([03-dois-consumidores.txt](evidencias/03-dois-consumidores.txt))
- DLQ (opcional, contêiner reiniciado): 20 guias por um consumidor (PID 28929). A mensagem inválida falhou 3 vezes (10:03:41, 10:03:56, 10:04:11) e não voltou mais; depois disso `guias` tinha 0 mensagens e `guias-dlq` tinha 1, com o corpo `{"hospital": "H-Recife"}`. ([04-dlq.txt](evidencias/04-dlq.txt))

- Execução manual (prints e vídeo): um consumidor (PID 32587) gerou as 20 guias e a mensagem inválida voltou com ApproximateReceiveCount de 1 a 7. Com dois consumidores, PID 33177 processou 10 guias (as ímpares) e PID 33161 processou 10 (as pares); a mensagem inválida foi recebida ora por um, ora pelo outro. Com a DLQ, o consumidor (PID 33974) gerou as 20 guias, a inválida foi recebida 3 vezes e depois estava em `guias-dlq`.

## Perguntas

**1. Por que o consumidor só apaga a mensagem depois de processar? O que aconteceria se apagasse antes?**

No SQS, quando o consumidor puxa uma mensagem, ela não some da fila na hora — ela só fica invisível por um tempinho (15 segundos, no nosso caso). O comando delete_message funciona como um "ok, já resolvi, pode jogar fora". Foi por isso que a mensagem sem requisicaoId deu erro, não chegou no delete e ficou voltando a cada 15 segundos, enquanto as outras 20 foram processadas e sumiram de vez. Se o código apagasse a mensagem antes de processar e desse algum pau no meio do caminho (ou o programa caísse), o pedido simplesmente evaporava. No Rota Vital, isso significaria um hospital pedindo uma guia de transporte e o sistema perdendo o pedido sem ninguém nem ficar sabendo.

**2. Com dois consumidores, como as mensagens se dividiram? A ordem foi mantida? O que a documentação do SQS diz sobre ordem nas filas padrão?**

Como a fila entrega cada mensagem para um consumidor de cada vez e deixa ela invisível para o resto, o trabalho se dividiu meio a meio automaticamente: o PID 33177 pegou as 10 ímpares (001 até 019) e o PID 33161 ficou com as 10 pares (002 até 020). Olhando cada terminal separado, as guias até saíram em ordem crescente, mas no geral a sequência inteira ficou quebrada entre os dois processos. De acordo com a documentação do Amazon SQS, as filas padrão (Standard) fazem apenas uma ordenação de "melhor esforço" (best-effort) — ou seja, elas até tentam manter a sequência, mas não garantem nada (isso é coisa de fila FIFO). Mesmo tendo saído certinho dentro de cada terminal nesse teste, isso foi só o resultado desta execução, e a fila padrão não garante essa ordem; na vida real, não dá para confiar que a ordem vai ser respeitada.

**3. A fila padrão garante entrega pelo menos uma vez. O que isso exige do consumidor? Como o tornariam idempotente?**

A entrega "pelo menos uma vez" garante que nenhuma mensagem se perca, mas abre brecha para duplicatas — por exemplo, se um consumidor demorar mais que o tempo de invisibilidade para processar, a fila acha que ele travou e manda a mesma mensagem para outro. Isso obriga o consumidor a ser idempotente, ou seja, processar a mesma coisa duas vezes tem que dar exatamente o mesmo resultado de processar uma vez só, sem fazer estrago. No Rota Vital, se a requisição R-007 chegasse duplicada, um sistema despreparado geraria duas guias de transporte para o mesmo pedido. Para resolver isso, a gente usa o requisicaoId como chave única: antes de gerar a guia, o código checa se aquele ID já foi atendido. Eu escrevi uma versão assim (consumidor_idempotente.py), que guarda os IDs já atendidos em um set em memória, mas não a executei nos testes e nos prints; esse set se perde se o programa reiniciar, então o ideal em produção é salvar esses IDs processados em um banco de dados; se o ID já estiver lá, o consumidor só ignora e apaga a mensagem.

**4. Explique o visibility timeout com o que viu na mensagem inválida. Para que serve uma DLQ?**

O visibility timeout é aquele tempo de "geladeira" (15 segundos no nosso teste) em que a mensagem fica escondida dos outros consumidores depois de ser lida. Na mensagem inválida sem requisicaoId, como o código quebrava e não apagava a mensagem, ela voltava a aparecer na fila religiosamente a cada 15 segundos, fazendo o contador ApproximateReceiveCount subir de 1 até 7. O problema é que uma mensagem "venenosa" assim nunca vai ser processada com sucesso e ficaria rodando em loop para sempre, gastando recurso à toa. É aí que entra a DLQ (Dead-Letter Queue): depois de um limite de falhas (maxReceiveCount, configurado como 3), o SQS desiste e joga essa mensagem problemática para a fila guias-dlq, deixando ela separada para a gente investigar o erro depois sem travar o fluxo principal.

**5. No Rota Vital, qual a diferença entre o hospital chamar a emissão de guia diretamente (síncrono) e passar por uma fila (assíncrono)? O que se ganha e o que se perde?**

No modelo síncrono, o hospital faz o pedido e fica travado esperando a resposta na hora (tipo uma chamada REST comum), enquanto no assíncrono ele só joga o pedido na fila e segue a vida, deixando o consumidor emitir a guia em segundo plano. Com a fila, a gente ganha muito em resiliência e escala: se o serviço de guias cair ou tiver um pico gigante de acessos, os pedidos ficam guardados na fila sem se perder e dá para subir vários consumidores (como os dois PIDs) para dar vazão. Por outro lado, perde-se a resposta imediata (o hospital só vai ter a confirmação depois) e ganha-se uma dor de cabeça extra na arquitetura, tendo que lidar com mensagens duplicadas, falta de ordem, DLQ e uma depuração mais trabalhosa. Para a emissão de guias de transporte do Rota Vital, o assíncrono faz muito mais sentido, porque o hospital não precisa ficar bloqueado esperando o documento na hora, mas o sistema não pode de jeito nenhum perder um pedido no meio do caminho.

## Uso de IA

- Ferramentas: Claude (chat, Anthropic) e Claude Code no VSCode.
- Finalidade:
  - Claude (chat): montar a estrutura do repositório, os scripts a partir do código do professor (produtor, consumidor, criação da fila com DLQ e uma versão idempotente do consumidor), os roteiros dos prints e do vídeo, e explicar os conceitos das cinco perguntas.
  - Claude Code (VSCode): rodar uma execução automatizada dos experimentos e gerar as saídas em texto da pasta `evidencias/` (arquivos `.txt`).
- Como validei: refiz os experimentos manualmente no meu terminal (prints 01 a 06 e vídeo), com os meus PIDs e resultados. Escrevi as respostas das perguntas com base nas explicações e nos resultados dos meus testes, e corrigi o trecho da pergunta 3 que não correspondia ao que eu executei. Conferi que as credenciais usadas são fictícias (ElasticMQ, `x`/`x`) e que não há chaves reais no repositório.
- Limitação: `consumidor_idempotente.py` foi escrito, mas não foi executado nos prints nem no vídeo.
