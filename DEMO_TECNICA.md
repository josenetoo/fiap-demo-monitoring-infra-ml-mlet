# Demo Técnica - Monitoramento de Pipeline ML

## Pré-requisitos

Antes de executar a demo, certifique-se de ter:

- Docker Desktop instalado e rodando (versão 24.x ou superior)
  - [macOS](https://docs.docker.com/desktop/install/mac-install/)
  - [Windows](https://docs.docker.com/desktop/install/windows-install/)
  - [Linux](https://docs.docker.com/desktop/install/linux-install/)
- Python 3.10+ instalado
- Portas 8000, 9090 e 3000 disponíveis
- Pelo menos 4GB de RAM disponível

**Sistema Operacional:** Este guia inclui comandos para macOS, Linux e Windows.

**Convenções:**
- Comandos que funcionam em todos os sistemas são mostrados apenas uma vez
- Quando há diferença, são mostradas as 3 variantes:
  - **macOS / Linux** ou **macOS / Linux / Windows (Git Bash):** Terminal Unix-like
  - **Windows (PowerShell):** PowerShell 5+ ou PowerShell Core
  - **Windows (CMD):** Command Prompt (quando necessário)

---

## Setup Inicial

### 1. Subir os serviços

**macOS / Linux:**
```bash
cd /caminho/para/mlet-monitoramento
docker-compose up -d
```

**Windows (PowerShell):**
```powershell
cd C:\caminho\para\mlet-monitoramento
docker-compose up -d
```

**Windows (CMD):**
```cmd
cd C:\caminho\para\mlet-monitoramento
docker-compose up -d
```

Aguardar ~30 segundos para inicialização.

### 2. Verificar status dos containers

```bash
docker-compose ps
```

Saída esperada:
```
NAME          STATUS    PORTS
ml-api        Up        0.0.0.0:8000->8000/tcp
prometheus    Up        0.0.0.0:9090->9090/tcp
grafana       Up        0.0.0.0:3000->3000/tcp
```

### 3. Testar API

**macOS / Linux / Windows (Git Bash):**
```bash
curl http://localhost:8000/health
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health
```

Saída esperada:
```json
{"status":"healthy","model_loaded":true,"version":"v1.0.0"}
```

### 4. Gerar dados iniciais

**macOS / Linux / Windows (Git Bash):**
```bash
# Predição 1 - setosa
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'

# Predição 2 - virginica
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [6.5, 3.0, 5.5, 1.8]}'

# Predição 3 - versicolor
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.9, 3.0, 4.2, 1.5]}'
```

**Windows (PowerShell):**
```powershell
# Predição 1 - setosa
Invoke-RestMethod -Method POST -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"features": [5.1, 3.5, 1.4, 0.2]}'

# Predição 2 - virginica
Invoke-RestMethod -Method POST -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"features": [6.5, 3.0, 5.5, 1.8]}'

# Predição 3 - versicolor
Invoke-RestMethod -Method POST -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"features": [5.9, 3.0, 4.2, 1.5]}'
```

### 5. Configurar Grafana

- Acessar http://localhost:3000
- Login: `admin` / Password: `admin`
- Skip change password
- Navegar: Dashboards → ML API Monitoring

---

## Parte 1: Arquitetura e Estrutura

### 1.1 Visualizar docker-compose.yml

**macOS / Linux:**
```bash
cat docker-compose.yml
```

**Windows (PowerShell):**
```powershell
Get-Content docker-compose.yml
```

**Windows (CMD):**
```cmd
type docker-compose.yml
```

O arquivo define 3 serviços:
- `ml-api`: Aplicação FastAPI (porta 8000)
- `prometheus`: Coleta de métricas (porta 9090)
- `grafana`: Visualização (porta 3000)

### 1.2 Estrutura de arquivos

**macOS / Linux:**
```bash
ls -la
```

**Windows (PowerShell):**
```powershell
Get-ChildItem
# ou
dir
```

**Windows (CMD):**
```cmd
dir
```

Principais diretórios:
- `app/`: Código FastAPI + modelo ML
- `prometheus/`: Configuração Prometheus
- `grafana/`: Dashboards e datasources

### 1.3 Código da aplicação

```bash
ls app/
```

Arquivos principais:
- `main.py`: API com endpoints
- `model.py`: Modelo Iris Classifier
- `metrics.py`: Instrumentação Prometheus
- `requirements.txt`: Dependências

Ver instrumentação:

```bash
cat app/metrics.py
```

---

## Parte 2: API FastAPI

### 2.1 Documentação interativa

Acessar: http://localhost:8000/docs

### 2.2 Testar endpoint /health

Via Swagger UI:
1. Expandir `GET /health`
2. "Try it out" → "Execute"

Via curl:
```bash
curl http://localhost:8000/health
```

### 2.3 Fazer predições

Via Swagger UI:
1. Expandir `POST /predict`
2. "Try it out"
3. Input: `{"features": [5.1, 3.5, 1.4, 0.2]}`
4. "Execute"

Via curl:
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

Resposta esperada:
```json
{
  "prediction": "setosa",
  "confidence": 0.97,
  "model_version": "v1.0.0",
  "latency_ms": 2.3
}
```

Outros exemplos:
- `[6.5, 3.0, 5.5, 1.8]` → virginica
- `[5.9, 3.0, 4.2, 1.5]` → versicolor

### 2.4 Simular falha (Opcional)

Para demonstrar monitoramento de erros:

**Opção 1: Curl manual**

**macOS / Linux / Windows (Git Bash):**
```bash
# Gerar alguns erros simulados
curl http://localhost:8000/fail
curl http://localhost:8000/fail
curl http://localhost:8000/fail
```

**Windows (PowerShell):**
```powershell
# Gerar alguns erros simulados
Invoke-RestMethod -Uri http://localhost:8000/fail
Invoke-RestMethod -Uri http://localhost:8000/fail
Invoke-RestMethod -Uri http://localhost:8000/fail
```

**Opção 2: Script automatizado**

**macOS / Linux:**
```bash
# Gerar 15 erros automaticamente
python3 load_test.py --with-errors
```

**Windows:**
```powershell
# Gerar 15 erros automaticamente
python load_test.py --with-errors
```

Saída esperada:
```
🔥 Gerando 15 erros simulados...
   Progresso: 5/15 erros gerados
   Progresso: 10/15 erros gerados
   Progresso: 15/15 erros gerados
✅ 15 erros gerados com sucesso
   Verifique os painéis 'Error Rate' e 'Failed Predictions' no Grafana!
```

Voltar ao Grafana e observar:
- Painel "Error Rate" mostrará taxa de erro
- Painel "Failed Predictions" mostrará contador de 15 falhas

---

## Parte 3: Métricas Prometheus

### 3.1 Visualizar métricas raw

Acessar: http://localhost:8000/metrics

Formato Prometheus:
```
# HELP ml_predictions_total Total number of predictions made
# TYPE ml_predictions_total counter
ml_predictions_total{status="success"} 6.0

ml_predictions_by_class_total{predicted_class="setosa"} 2.0
ml_predictions_by_class_total{predicted_class="versicolor"} 2.0
ml_predictions_by_class_total{predicted_class="virginica"} 2.0

ml_inference_duration_seconds_bucket{le="0.005"} 6.0
ml_inference_duration_seconds_sum 0.014
ml_inference_duration_seconds_count 6.0
```

### 3.2 Prometheus UI

Acessar: http://localhost:9090

### 3.3 Queries PromQL

**Query 1: Total de predições**
```promql
ml_predictions_total
```

**Query 2: Taxa por segundo**
```promql
rate(ml_predictions_total[1m])
```

**Query 3: Latência p95**
```promql
histogram_quantile(0.95, rate(ml_inference_duration_seconds_bucket[1m]))
```

**Query 4: Distribuição por classe**
```promql
ml_predictions_by_class_total
```

### 3.4 Verificar targets

Navegar: Status → Targets

Verificar:
- Job: `ml-api`
- State: UP
- Last Scrape: < 30s

---

## Parte 4: Dashboard Grafana

### 4.1 Acessar dashboard

URL: http://localhost:3000

Navegar: Dashboards → ML API Monitoring

### 4.2 Painéis disponíveis

**Prediction Rate**
- Query: `rate(ml_predictions_total{status="success"}[1m])`
- Mostra: Requisições por segundo

**Inference Latency**
- 3 linhas: p50, p95, p99
- Por que múltiplos percentis: Média esconde outliers

**Predictions by Class**
- Distribuição das predições
- Útil para detectar mudanças no padrão de input

**Error Rate**
- Gauge com thresholds: Verde (<1%), Amarelo (1-5%), Vermelho (>5%)

**Stats (números)**
- Total Predictions
- Successful
- Failed
- Average Latency (p95)

### 4.3 Auto-refresh

Dashboard atualiza automaticamente a cada 5 segundos.

---

## Parte 5: Teste de Carga

### 5.1 Executar script de carga

**Uso do script load_test.py:**

| Comando | O que faz | Quando usar |
|---------|-----------|-------------|
| `python3 load_test.py` (macOS/Linux) <br> `python load_test.py` (Windows) | Teste de carga completo (100 + 500 + 1000 requests) | Para testar performance e ver throughput |
| `python3 load_test.py --with-errors` (macOS/Linux) <br> `python load_test.py --with-errors` (Windows) | Gera 15 erros simulados | Para testar monitoramento de falhas |

**macOS / Linux:**
```bash
# Opção 1: Teste de carga completo (padrão)
python3 load_test.py

# Opção 2: Apenas gerar erros simulados
python3 load_test.py --with-errors
```

**Windows:**
```powershell
# Opção 1: Teste de carga completo (padrão)
python load_test.py

# Opção 2: Apenas gerar erros simulados
python load_test.py --with-errors
```

**Teste completo** executa 3 testes progressivos:
- Teste 1: 100 requests, 5 workers
- Teste 2: 500 requests, 10 workers
- Teste 3: 1000 requests, 20 workers

### 5.2 Observar métricas em tempo real

Durante os testes, observar no Grafana:

**Prediction Rate**
- Spikes de throughput durante cada teste
- Padrão de carga visível

**Latency**
- p50 se mantém estável
- p95 aumenta com carga
- p99 pode ter spikes (aceitável)

**Predictions by Class**
- Distribuição das predições geradas

**Error Rate**
- Deve permanecer em 0%

### 5.3 Resultados esperados

**Teste 1:**
```
Requests/segundo: ~40 req/s
Sucessos: 100/100 (100%)
Latência média: ~11ms
```

**Teste 2:**
```
Requests/segundo: ~70 req/s
Sucessos: 500/500 (100%)
Latência média: ~13ms
```

**Teste 3:**
```
Requests/segundo: ~68 req/s
Sucessos: 1000/1000 (100%)
Latência média: ~18ms
```

---

## Comandos Úteis

### Testar erro simulado

**macOS / Linux / Windows (Git Bash):**
```bash
# Gerar 1 erro
curl http://localhost:8000/fail

# Gerar 15 erros automaticamente
python3 load_test.py --with-errors

# Ver ajuda
python3 load_test.py --help
```

**Windows (PowerShell):**
```powershell
# Gerar 1 erro
Invoke-RestMethod -Uri http://localhost:8000/fail

# Gerar 15 erros automaticamente
python load_test.py --with-errors

# Ver ajuda
python load_test.py --help
```

### Ver logs

```bash
# Logs de todos os serviços
docker-compose logs -f

# Logs da API
docker-compose logs -f ml-api

# Logs do Prometheus
docker-compose logs -f prometheus

# Logs do Grafana
docker-compose logs -f grafana
```

### Reiniciar serviços

```bash
# Reiniciar API
docker-compose restart ml-api

# Reiniciar Prometheus
docker-compose restart prometheus

# Reiniciar Grafana
docker-compose restart grafana
```

### Reconstruir e reiniciar

```bash
# Parar tudo
docker-compose down

# Parar e remover volumes (limpar dados)
docker-compose down -v

# Reconstruir e subir
docker-compose up --build -d
```

### Predição manual rápida

**macOS / Linux / Windows (Git Bash):**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Method POST -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

---

## Queries Prometheus Úteis

```promql
# Total de predições
ml_predictions_total

# Taxa por segundo (últimos 1 minuto)
rate(ml_predictions_total[1m])

# Latência p50
histogram_quantile(0.50, rate(ml_inference_duration_seconds_bucket[1m]))

# Latência p95
histogram_quantile(0.95, rate(ml_inference_duration_seconds_bucket[1m]))

# Latência p99
histogram_quantile(0.99, rate(ml_inference_duration_seconds_bucket[1m]))

# Predições por classe
ml_predictions_by_class_total

# Taxa de erro
rate(ml_predictions_total{status="error"}[5m]) / rate(ml_predictions_total[5m])

# Latência média
rate(ml_inference_duration_seconds_sum[1m]) / rate(ml_inference_duration_seconds_count[1m])
```

---

## Troubleshooting

### API não responde

```bash
# Verificar logs
docker-compose logs ml-api

# Reiniciar
docker-compose restart ml-api

# Verificar health
curl http://localhost:8000/health
```

### Grafana não mostra dados

```bash
# Verificar se Prometheus está coletando
curl http://localhost:9090/api/v1/targets

# Verificar métricas disponíveis
curl http://localhost:8000/metrics

# Reiniciar Grafana
docker-compose restart grafana
```

### Porta ocupada (macOS)

Se porta 3000 estiver ocupada (AirPlay Receiver):
- Desabilitar: System Preferences > Sharing > AirPlay Receiver
- Ou alterar porta no `docker-compose.yml`: `3001:3000`

### Reconstruir do zero

```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

Aguardar 30s e gerar dados iniciais novamente.

---

## URLs de Acesso

- API (Swagger): http://localhost:8000/docs
- API (Health): http://localhost:8000/health
- Métricas (Raw): http://localhost:8000/metrics
- Prometheus: http://localhost:9090
- Prometheus Targets: http://localhost:9090/targets
- Grafana: http://localhost:3000 (admin/admin)
- Dashboard: http://localhost:3000/d/ml-api-monitoring

---

## 🗑️ Limpeza de Recursos

Após finalizar a demo, você pode limpar todos os recursos criados.

### Opção 1: Parar containers (mantém dados)

Parar sem remover containers e volumes:

**Todos os sistemas:**
```bash
docker-compose stop
```

Para reiniciar depois:
```bash
docker-compose start
```

### Opção 2: Remover containers (mantém imagens)

Parar e remover containers, mas manter volumes de dados:

**Todos os sistemas:**
```bash
docker-compose down
```

**O que remove:**
- ✅ Containers (ml-api, prometheus, grafana)
- ❌ Volumes de dados (métricas do Prometheus, configs do Grafana)
- ❌ Imagens Docker

### Opção 3: Limpeza completa (remove tudo)

Remover containers, volumes E rede:

**Todos os sistemas:**
```bash
docker-compose down -v
```

**O que remove:**
- ✅ Containers
- ✅ Volumes de dados (perde histórico de métricas)
- ✅ Rede criada pelo docker-compose
- ❌ Imagens Docker (ficam em cache)

### Opção 4: Limpeza total + imagens

Remover TUDO incluindo imagens Docker:

**macOS / Linux:**
```bash
# Parar e remover containers + volumes
docker-compose down -v

# Remover imagens
docker image rm mlet-monitoramento-ml-api
docker image rm prom/prometheus:v2.48.0
docker image rm grafana/grafana:10.2.2
```

**Windows (PowerShell):**
```powershell
# Parar e remover containers + volumes
docker-compose down -v

# Remover imagens
docker image rm mlet-monitoramento-ml-api
docker image rm prom/prometheus:v2.48.0
docker image rm grafana/grafana:10.2.2
```

### Opção 5: Limpar sistema Docker (cuidado!)

Para liberar espaço, limpar TODOS os recursos Docker não utilizados:

**⚠️ ATENÇÃO:** Isso afeta TODOS os projetos Docker no seu sistema!

**Todos os sistemas:**
```bash
# Ver quanto espaço está sendo usado
docker system df

# Limpar apenas recursos não utilizados
docker system prune

# Limpar tudo (containers parados, redes, imagens, cache)
docker system prune -a

# Limpar tudo incluindo volumes
docker system prune -a --volumes
```

### Verificar limpeza

**Verificar containers:**
```bash
docker ps -a | grep mlet
```

Se não mostrar nada = tudo limpo ✅

**Verificar imagens:**
```bash
docker images | grep -E "mlet|prometheus|grafana"
```

**Verificar volumes:**
```bash
docker volume ls | grep mlet
```

**Espaço liberado:**
```bash
docker system df
```

---

## 📋 Resumo de Limpeza

| Comando | Remove | Mantém | Quando usar |
|---------|--------|--------|-------------|
| `docker-compose stop` | Nada | Tudo | Pausa temporária |
| `docker-compose down` | Containers | Volumes + Imagens | Fim da demo, quer manter dados |
| `docker-compose down -v` | Containers + Volumes | Imagens | Limpar dados mas manter imagens |
| `down -v` + `image rm` | Tudo | Nada | Limpeza total |
| `docker system prune -a` | Tudo do Docker | Nada | Liberar espaço (todos projetos) |

---

## 🔄 Recomeçar do Zero

Se quiser recomeçar a demo do zero:

**Todos os sistemas:**
```bash
# 1. Limpar tudo
docker-compose down -v

# 2. Rebuild (opcional, se mudou código)
docker-compose build --no-cache

# 3. Subir novamente
docker-compose up -d

# 4. Aguardar inicialização
sleep 30

# 5. Gerar dados iniciais
# (repetir comandos da seção "4. Gerar dados iniciais")
```
