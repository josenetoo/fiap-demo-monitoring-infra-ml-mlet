"""
Modelo de ML - Classificador de Iris
"""

from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris
import numpy as np
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


class IrisClassifier:
    """
    Classificador simples de flores Iris
    
    Usa RandomForest treinado no dataset clássico Iris
    """
    
    def __init__(self):
        self.model = None
        self.classes = None
        self._train()
        
    def _train(self):
        """Treina o modelo com o dataset Iris"""
        logger.info("Training Iris classifier...")
        
        # Carregar dataset
        iris = load_iris()
        X, y = iris.data, iris.target
        self.classes = iris.target_names
        
        # Treinar modelo
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=5
        )
        self.model.fit(X, y)
        
        # Calcular acurácia
        accuracy = self.model.score(X, y)
        logger.info(f"Model trained. Training accuracy: {accuracy:.3f}")
        
    def predict(self, features: List[float]) -> Tuple[str, float]:
        """
        Faz predição para uma lista de features
        
        Args:
            features: Lista com 4 valores [sepal_length, sepal_width, petal_length, petal_width]
            
        Returns:
            Tupla (classe_prevista, confiança)
        """
        if len(features) != 4:
            raise ValueError(f"Expected 4 features, got {len(features)}")
        
        # Converter para numpy array
        X = np.array(features).reshape(1, -1)
        
        # Predição
        prediction_idx = self.model.predict(X)[0]
        prediction_class = self.classes[prediction_idx]
        
        # Confiança (probabilidade da classe prevista)
        probabilities = self.model.predict_proba(X)[0]
        confidence = float(probabilities[prediction_idx])
        
        return prediction_class, confidence
    
    def is_loaded(self) -> bool:
        """Verifica se o modelo está carregado"""
        return self.model is not None
    
    def get_classes(self) -> List[str]:
        """Retorna lista de classes possíveis"""
        return list(self.classes) if self.classes is not None else []
