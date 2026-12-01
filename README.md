# Atividade Individual 2 — Mensageria (Rota Vital)

Aluno: Caio Martins Oliveira · ADS · CESAR School · Infraestrutura de Software 2026.2

Fila compatível com o Amazon SQS, um produtor e dois consumidores, gerando a guia de transporte de cada requisição do Rota Vital.

- Vídeo (até 3 min): **COMPLETAR (link)**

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

| Arquivo | O que mostra |
|---|---|
| COMPLETAR | ElasticMQ no ar |
| COMPLETAR | Fila criada com VisibilityTimeout=15 |
| COMPLETAR | Produtor: "21 mensagens enviadas" |
| COMPLETAR | Um consumidor: 20 guias geradas |
| COMPLETAR | Mensagem inválida voltando com ApproximateReceiveCount aumentando |
| COMPLETAR | Dois consumidores (PIDs diferentes) dividindo as mensagens |

## Resultado observado

Preencher com o que aconteceu na sua execução (não copie de outro lugar):

- Um consumidor: COMPLETAR (quantas guias, intervalo da mensagem inválida, contagem de recebimentos)
- Dois consumidores: COMPLETAR (quantas mensagens cada PID processou; a ordem foi mantida?)

## Perguntas

**1. Por que o consumidor só apaga a mensagem depois de processar? O que aconteceria se apagasse antes?**

COMPLETAR

**2. Com dois consumidores, como as mensagens se dividiram? A ordem foi mantida? O que a documentação do SQS diz sobre ordem nas filas padrão?**

COMPLETAR

**3. A fila padrão garante entrega pelo menos uma vez. O que isso exige do consumidor? Como o tornariam idempotente?**

COMPLETAR

**4. Explique o visibility timeout com o que viu na mensagem inválida. Para que serve uma DLQ?**

COMPLETAR

**5. No Rota Vital, qual a diferença entre o hospital chamar a emissão de guia diretamente (síncrono) e passar por uma fila (assíncrono)? O que se ganha e o que se perde?**

COMPLETAR

## Uso de IA

COMPLETAR com a sua descrição. Modelo de partida, ajuste ao que de fato aconteceu:

- Ferramenta: Claude (Anthropic).
- Finalidade: apoio para montar a estrutura do repositório, conferir os scripts e tirar dúvidas sobre os conceitos de fila.
- Como validei: executei os comandos na minha máquina, conferi as saídas e as evidências, e escrevi as respostas com as minhas palavras.
