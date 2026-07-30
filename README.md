# 🎯 ML Monitoring Demo - Live FIAP Pós-Tech

Demo prática de monitoramento de pipeline de ML com Prometheus e Grafana.

## 📋 Pré-requisitos

- **Docker Desktop** instalado e rodando
  - [macOS](https://docs.docker.com/desktop/install/mac-install/)
  - [Windows](https://docs.docker.com/desktop/install/windows-install/)
- 4GB RAM disponível
- Portas livres: 8000, 9090, 3000

## 🚀 Como Rodar

### 1. Clone e navegue para o diretório
```bash
git clone <URL>
cd mlet-monitoramento
```

### 2. Inicie todos os serviços
```bash
docker-compose up --build
```

Aguarde ~30 segundos até ver:
```
ml-api     | INFO:     Application startup complete.
prometheus | Server is ready to receive web requests.
grafana    | HTTP Server Listen
```

### 3. Acesse os serviços

| Serviço | URL | Credenciais |
|---------|-----|-------------|
| **API FastAPI** | http://localhost:8000/docs | - |
| **Prometheus** | http://localhost:9090 | - |
| **Grafana** | http://localhost:3000 | admin / admin |
| **Métricas** | http://localhost:8000/metrics | - |

## 🧪 Testar a API

### Via Swagger UI (mais fácil)
1. Abra http://localhost:8000/docs
2. Clique em `POST /predict`
3. Clique em "Try it out"
4. Use o exemplo:
```json
{
  "features": [5.1, 3.5, 1.4, 0.2]
}
```
5. Clique "Execute"

### Via curl (macOS / Linux / Git Bash)
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

### Via PowerShell (Windows)
```powershell
Invoke-RestMethod -Method POST -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

### Resposta esperada
```json
{
  "prediction": "setosa",
  "confidence": 0.97,
  "model_version": "v1.0.0",
  "latency_ms": 2.5
}
```

## 📊 Ver Métricas e Dashboard

### Métricas Prometheus (formato raw)
http://localhost:8000/metrics

### Prometheus UI
1. Abra http://localhost:9090
2. Vá em "Graph"
3. Digite queries, por exemplo:
   - `ml_predictions_total`
   - `rate(ml_predictions_total[1m])`
   - `histogram_quantile(0.95, ml_inference_duration_seconds_bucket)`

### Grafana Dashboard
1. Abra http://localhost:3000
2. Login: `admin` / `admin` (pode pular troca de senha)
3. O dashboard "ML API Monitoring" já está provisionado automaticamente
4. Navegue: Home > Dashboards > ML API Monitoring

## 🔥 Simular Carga

**Teste de carga progressivo:**
```bash
# Instalar dependência (se necessário)
pip install requests

# Rodar teste de carga completo (3 testes progressivos)
python load_test.py
```

O script executa 3 testes automaticamente:
1. **Carga Leve**: 100 requests, 5 workers (~2s)
2. **Carga Média**: 500 requests, 10 workers (~7s)
3. **Carga Pesada**: 1000 requests, 20 workers (~15s)

Volte no Grafana e veja os gráficos atualizando em tempo real!

### 📊 Modos de Uso do load_test.py

| Modo | Comando | Duração | Objetivo |
|------|---------|---------|----------|
| **Teste de Carga** | `python3 load_test.py` | ~25-30s | Ver throughput, latência, escalabilidade |
| **Teste de Erros** | `python3 load_test.py --with-errors` | ~3-5s | Testar monitoramento de falhas |

**Exemplo - Teste de Carga:**
```bash
$ python3 load_test.py
⏳ Aguardando API ficar disponível...
✅ API disponível!

📊 Executando testes progressivos...
Pressione ENTER para iniciar o Teste 1 (Carga Leve)...

🟢 Teste 1: Carga Leve
════════════════════════════════════════════════════════════
✅ Teste Concluído!
════════════════════════════════════════════════════════════
Duração total:        2.34s
Requests/segundo:     42.74 req/s
Sucessos:             100/100 (100.0%)
Latência média:       11.23ms
```

**Exemplo - Teste de Erros:**
```bash
$ python3 load_test.py --with-errors
⏳ Aguardando API ficar disponível...
✅ API disponível!

🔥 Gerando 15 erros simulados...
   Progresso: 5/15 erros gerados
   Progresso: 10/15 erros gerados
   Progresso: 15/15 erros gerados
✅ 15 erros gerados com sucesso
   Verifique os painéis 'Error Rate' e 'Failed Predictions' no Grafana!
```

### Simular Erros (Opcional)

Para testar monitoramento de falhas:

**Opção 1: Gerar erro individual**
```bash
# Gerar erro simulado manualmente
curl http://localhost:8000/fail
```

**Opção 2: Gerar múltiplos erros automaticamente**
```bash
# Gerar 15 erros de uma vez (flag --with-errors)
python3 load_test.py --with-errors
```

**Saída esperada do script:**
```
⏳ Aguardando API ficar disponível...
✅ API disponível!

🔥 Gerando 15 erros simulados...
   Progresso: 5/15 erros gerados
   Progresso: 10/15 erros gerados
   Progresso: 15/15 erros gerados
✅ 15 erros gerados com sucesso
   Verifique os painéis 'Error Rate' e 'Failed Predictions' no Grafana!

════════════════════════════════════════════════════════════
✨ Erros gerados! Verifique o Grafana.
════════════════════════════════════════════════════════════
```

Os painéis "Error Rate" e "Failed Predictions" no Grafana mostrarão os erros.

**Voltar ao normal:**
Para limpar os erros, faça algumas predições bem-sucedidas:
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'
```

## 🛑 Parar Tudo

```bash
# Parar e remover containers
docker-compose down

# Parar e remover containers + volumes (limpa dados)
docker-compose down -v
```

## 🔧 Troubleshooting

### ❌ Erro: "port 3000 is already allocated" (macOS)
**Causa:** macOS usa porta 3000 para AirPlay Receiver

**Solução 1:** Desabilitar AirPlay
- System Preferences > Sharing > Desmarque "AirPlay Receiver"

**Solução 2:** Mudar porta no `docker-compose.yml`
```yaml
grafana:
  ports:
    - "3001:3000"  # Acessar em localhost:3001
```

### ❌ Erro: "WSL 2 installation is incomplete" (Windows)
```bash
wsl --install
```
Depois reinicie o computador.

### ❌ Erro: "Cannot connect to Docker daemon"
- Abra o Docker Desktop
- Aguarde o ícone ficar verde
- Tente novamente

### ❌ Dashboard Grafana não aparece
1. Verifique que todos containers estão rodando:
```bash
docker-compose ps
```

2. Reinicie o Grafana:
```bash
docker-compose restart grafana
```

### ❌ API retorna erro 500
Veja os logs:
```bash
docker-compose logs ml-api
```

## 📚 Arquitetura

```
┌─────────────┐
│   Cliente   │
└──────┬──────┘
       │ POST /predict
       ▼
┌──────────────────────┐
│   FastAPI (8000)     │
│  - Modelo Iris       │
│  - Instrumentação    │
└──────┬───────────────┘
       │ expõe /metrics
       ▼
┌──────────────────────┐
│  Prometheus (9090)   │
│  - Coleta a cada 15s │
└──────┬───────────────┘
       │ datasource
       ▼
┌──────────────────────┐
│   Grafana (3000)     │
│  - Dashboards        │
└──────────────────────┘
```

## 🎓 Para Alunos FIAP

Este é um exemplo simplificado para fins didáticos. Em produção você também precisaria:

- **Segurança:** Autenticação, HTTPS, secrets management
- **Alta Disponibilidade:** Load balancers, replicas
- **Persistência:** Volumes persistentes, backups
- **Logs:** ELK Stack, Loki
- **Traces:** OpenTelemetry, Jaeger
- **Monitoramento de Modelo:** Data drift, model quality (Fase 4!)

## 📖 Recursos Adicionais

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Dashboards](https://grafana.com/grafana/dashboards/)
- [FastAPI Metrics](https://github.com/trallnag/prometheus-fastapi-instrumentator)
- [Google SRE Book](https://sre.google/books/) (gratuito)

## 🎯 Guia Rápido de Comandos

```bash
# Subir todos os serviços
docker-compose up -d

# Fazer uma predição
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [5.1, 3.5, 1.4, 0.2]}'

# Teste de carga completo (3 testes progressivos)
python3 load_test.py

# Gerar erros simulados (testar monitoramento de falhas)
python3 load_test.py --with-errors

# Ver ajuda do script de teste
python3 load_test.py --help

# Ver logs em tempo real
docker-compose logs -f ml-api

# Reiniciar API (após mudanças)
docker-compose restart ml-api

# Parar tudo
docker-compose down
```

## 🤝 Contribuindo

Encontrou um bug? Tem uma sugestão? Abra uma issue!

## 📄 Licença

MIT License - use à vontade para aprender!
