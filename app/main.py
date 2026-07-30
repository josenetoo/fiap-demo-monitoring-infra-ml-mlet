"""
API FastAPI para inferência de modelo ML com monitoramento
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import time
import logging

from model import IrisClassifier
from metrics import (
    predictions_total,
    predictions_by_class,
    prediction_errors_total,
    inference_duration_seconds,
    model_info,
    record_prediction,
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Criar aplicação FastAPI
app = FastAPI(
    title="ML Monitoring Demo API",
    description="API de predição de flores Iris com monitoramento",
    version="1.0.0",
)

# Carregar modelo
model = IrisClassifier()
MODEL_VERSION = "v1.0.0"

# Definir schema de entrada
class PredictionInput(BaseModel):
    features: List[float] = Field(
        ...,
        description="4 features: sepal_length, sepal_width, petal_length, petal_width",
        min_length=4,
        max_length=4,
        examples=[[5.1, 3.5, 1.4, 0.2]]
    )

# Definir schema de saída
class PredictionOutput(BaseModel):
    prediction: str = Field(..., description="Classe prevista (setosa, versicolor, virginica)")
    confidence: float = Field(..., description="Confiança da predição (0-1)")
    model_version: str = Field(..., description="Versão do modelo")
    latency_ms: float = Field(..., description="Latência da inferência em ms")


@app.on_event("startup")
async def startup_event():
    """Evento executado ao iniciar a aplicação"""
    logger.info(f"Starting ML API - Model version: {MODEL_VERSION}")
    # Registrar informação do modelo no Prometheus
    model_info.labels(version=MODEL_VERSION, model_type="RandomForest").set(1)


@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "message": "ML Monitoring Demo API",
        "version": MODEL_VERSION,
        "docs": "/docs",
        "metrics": "/metrics",
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model.is_loaded(),
        "version": MODEL_VERSION,
    }


@app.get("/fail")
async def simulate_failure():
    """
    Endpoint para simular falhas (apenas para demo/testes)
    Incrementa métricas de erro sem fazer predição real
    """
    # Incrementar métricas de erro
    predictions_total.labels(status="error").inc()
    prediction_errors_total.labels(error_type="SimulatedError").inc()
    
    logger.warning("Simulated failure triggered via /fail endpoint")
    
    raise HTTPException(
        status_code=500,
        detail="Simulated failure for monitoring demo"
    )


@app.post("/predict", response_model=PredictionOutput)
async def predict(input_data: PredictionInput):
    """
    Endpoint de predição
    
    Recebe 4 features e retorna a classe prevista com confiança
    """
    start_time = time.time()
    
    try:
        # Fazer predição
        prediction, confidence = model.predict(input_data.features)
        
        # Calcular latência
        latency_ms = (time.time() - start_time) * 1000
        
        # Registrar métricas
        record_prediction(
            prediction=prediction,
            latency_seconds=latency_ms / 1000,
            success=True
        )
        
        # Log estruturado
        logger.info(
            f"Prediction successful: class={prediction}, "
            f"confidence={confidence:.3f}, latency={latency_ms:.2f}ms"
        )
        
        return PredictionOutput(
            prediction=prediction,
            confidence=confidence,
            model_version=MODEL_VERSION,
            latency_ms=latency_ms,
        )
        
    except Exception as e:
        # Registrar erro nas métricas
        predictions_total.labels(status="error").inc()
        prediction_errors_total.labels(error_type=type(e).__name__).inc()
        
        logger.error(f"Prediction error: {str(e)}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )


@app.get("/metrics")
async def metrics():
    """
    Endpoint de métricas Prometheus
    
    Expõe métricas em formato que o Prometheus pode scrape
    """
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    from fastapi.responses import Response
    
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/model/info")
async def model_info_endpoint():
    """Informações sobre o modelo"""
    return {
        "version": MODEL_VERSION,
        "type": "RandomForestClassifier",
        "classes": model.get_classes(),
        "n_features": 4,
        "framework": "scikit-learn",
    }


# Adicionar middleware para logging de requests
@app.middleware("http")
async def log_requests(request, call_next):
    """Middleware para logar todas as requisições"""
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} "
        f"status={response.status_code} duration={process_time*1000:.2f}ms"
    )
    
    return response
