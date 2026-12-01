#!/usr/bin/env bash
# Opcional: fila "guias" com DLQ. Depois de 3 recebimentos sem apagar,
# a mensagem vai para "guias-dlq".
set -e
export AWS_ACCESS_KEY_ID=x AWS_SECRET_ACCESS_KEY=x AWS_DEFAULT_REGION=us-east-1
EP="--endpoint-url http://localhost:9324"

DLQ_URL=$(aws sqs create-queue --queue-name guias-dlq $EP --query QueueUrl --output text)
# O ARN vem da própria fila (o formato muda de emulador para emulador)
DLQ_ARN=$(aws sqs get-queue-attributes --queue-url "$DLQ_URL" --attribute-names QueueArn $EP --query Attributes.QueueArn --output text)
echo "DLQ: $DLQ_URL ($DLQ_ARN)"
aws sqs create-queue --queue-name guias $EP --attributes "{
  \"VisibilityTimeout\": \"15\",
  \"RedrivePolicy\": \"{\\\"deadLetterTargetArn\\\":\\\"$DLQ_ARN\\\",\\\"maxReceiveCount\\\":\\\"3\\\"}\"
}"
echo "Filas criadas. Veja a DLQ com:"
echo "aws sqs receive-message --queue-url $DLQ_URL $EP"
