"""
Métricas Prometheus para monitoramento
"""

from prometheus_client import Counter, Histogram, Gauge, Info


# ============================================
# MÉTRICAS DE NEGÓCIO / APLICAÇÃO
# ============================================

# Contador de predições totais
predictions_total = Counter(
    'ml_predictions_total',
    'Total number of predictions made',
    ['status']  # labels: success, error
)

# Contador de predições por classe
predictions_by_class = Counter(
    'ml_predictions_by_class_total',
    'Number of predictions per class',
    ['predicted_class']  # labels: setosa, versicolor, virginica
)

# Contador de erros
prediction_errors_total = Counter(
    'ml_prediction_errors_total',
    'Total number of prediction errors',
    ['error_type']  # labels: ValueError, RuntimeError, etc
)

# Histograma de latência de inferência
inference_duration_seconds = Histogram(
    'ml_inference_duration_seconds',
    'Time spent on model inference',
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

# Histograma de latência total (request completo)
request_duration_seconds = Histogram(
    'ml_request_duration_seconds',
    'Total request duration',
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
)


# ============================================
# MÉTRICAS DE QUALIDADE DO MODELO
# ============================================

# Distribuição de confiança das predições
prediction_confidence = Histogram(
    'ml_prediction_confidence',
    'Confidence score distribution',
    buckets=[0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99, 1.0]
)

# Gauge para baixa confiança (potencial problema)
low_confidence_predictions = Counter(
    'ml_low_confidence_predictions_total',
    'Predictions with confidence below threshold',
    ['threshold']
)


# ============================================
# MÉTRICAS DE INFRAESTRUTURA / MODELO
# ============================================

# Info sobre o modelo
model_info = Gauge(
    'ml_model_info',
    'Information about the ML model',
    ['version', 'model_type']
)

# Gauge para memória do modelo (simulado)
model_memory_bytes = Gauge(
    'ml_model_memory_bytes',
    'Memory used by the model in bytes'
)


# ============================================
# FUNÇÕES AUXILIARES
# ============================================

def record_prediction(prediction: str, latency_seconds: float, success: bool):
    """
    Registra uma predição nas métricas
    
    Args:
        prediction: Classe prevista
        latency_seconds: Latência em segundos
        success: Se foi sucesso ou erro
    """
    # Status
    status = "success" if success else "error"
    predictions_total.labels(status=status).inc()
    
    if success:
        # Classe prevista
        predictions_by_class.labels(predicted_class=prediction).inc()
        
        # Latência
        inference_duration_seconds.observe(latency_seconds)


def record_confidence(confidence: float, threshold: float = 0.7):
    """
    Registra confiança da predição
    
    Args:
        confidence: Valor de confiança (0-1)
        threshold: Threshold para considerar baixa confiança
    """
    prediction_confidence.observe(confidence)
    
    if confidence < threshold:
        low_confidence_predictions.labels(threshold=str(threshold)).inc()
