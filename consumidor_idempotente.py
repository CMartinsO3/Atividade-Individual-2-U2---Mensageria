"""Opcional (pergunta 3): consumidor que ignora pedido já processado.

A fila padrão entrega "pelo menos uma vez": a mesma mensagem pode chegar
duas vezes. Aqui guardamos os requisicaoId já atendidos e pulamos repetidos.
Limite desta versão: o registro fica em memória, então some se o processo
reiniciar. Em produção seria uma tabela no banco com chave única.
"""
import json, os, boto3

ENDPOINT = os.environ.get("SQS_ENDPOINT", "http://localhost:9324")

sqs = boto3.client(
    "sqs", endpoint_url=ENDPOINT, region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x")
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]

ja_processados = set()


def processar(pedido):
    if "requisicaoId" not in pedido:
        raise ValueError("mensagem sem requisicaoId")
    rid = pedido["requisicaoId"]
    if rid in ja_processados:
        print(os.getpid(), "duplicada, ignorada:", rid, flush=True)
        return
    ja_processados.add(rid)
    print(os.getpid(), "guia G-" + rid, pedido.get("hospital"), flush=True)


while True:
    resp = sqs.receive_message(
        QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=10,
        MessageSystemAttributeNames=["ApproximateReceiveCount"])
    for m in resp.get("Messages", []):
        try:
            processar(json.loads(m["Body"]))
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
        except Exception as e:
            print("falhou; volta para a fila:", e, m.get("Attributes"), flush=True)
