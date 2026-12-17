# Creators DDC

Painel que acompanha se as criadoras de conteúdo parceiras da DDC Clinic
Fisioterapia Ativa postaram sobre a clínica no mês, com meta por criadora,
status e métricas dos posts.

## Rodando local

```bash
cp .env.example .env
docker compose up --build
```

Acesse `http://localhost:8000` (usuário/senha definidos em `AUTH_USER`/`AUTH_PASS`).

## Testes

```bash
pip install -r requirements.txt
pytest
```

## Variáveis de ambiente

Ver `.env.example`. `IG_USER_ID` e `IG_TOKEN` são obrigatórias para a
sincronização com o Instagram (Business Discovery); sem elas o painel funciona
só para cadastro manual, com a sincronização desabilitada.

## Deploy em produção

Build a partir do `Dockerfile` (não usar o `docker-compose.yml`, que é só para
uso local). Porta `8000`, healthcheck em `/healthz`, volume persistente
montado em `/data`, variáveis de ambiente configuradas na plataforma.
