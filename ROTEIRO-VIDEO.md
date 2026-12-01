# Roteiro do vídeo (até 3 min) — gravação de tela

Antes de gravar: deixe 4 terminais abertos na pasta `mensageria/`, com `export AWS_ACCESS_KEY_ID=x AWS_SECRET_ACCESS_KEY=x AWS_DEFAULT_REGION=us-east-1` já feito nos terminais que usam a aws CLI. Aumente a fonte do terminal.

| Tempo | O que mostrar | O que dizer (com as suas palavras) |
|---|---|---|
| 0:00–0:20 | Terminal 1: `docker run ... elasticmq-native`; terminal 2: `aws sqs create-queue ... VisibilityTimeout=15` | A fila no ar e criada com visibility timeout de 15 s |
| 0:20–0:50 | Terminais 2 e 3: dois `python3 consumidor.py` rodando (PIDs diferentes) | Dois consumidores esperando mensagens |
| 0:50–1:30 | Terminal 4: `python3 produtor.py`; voltar aos consumidores | O produtor publicou 21 mensagens; as guias estão divididas entre os PIDs; a ordem não é garantida |
| 1:30–2:30 | Mensagem de erro "mensagem sem requisicaoId" reaparecendo a cada 15 s, com ApproximateReceiveCount subindo | Como o consumidor não apagou, a mensagem voltou depois do visibility timeout |
| 2:30–3:00 | Opcional: DLQ (`criar_fila_com_dlq.sh`) ou fechamento | O que a DLQ resolve; resumo |

Dica: o item da mensagem inválida precisa de ~45 s para mostrar 3 voltas; deixe a tela gravando e corte se passar de 3 minutos.
