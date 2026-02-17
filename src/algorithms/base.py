"""Base class for causal discovery algorithms"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import numpy as np
import time
from src.utils.logger import logger, log_performance


class CausalDiscoveryAlgorithm(ABC):
    """Abstract base class for causal discovery algorithms"""
    
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.params = kwargs
        self.graph = None
        self.execution_time = None
        
    @abstractmethod
    def fit(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """
        Fit the causal discovery algorithm
        
        Args:
            data: Input data matrix (n_samples, n_variables)
            
        Returns:
            Adjacency matrix representing the causal graph
        """
        pass
    
    def fit_with_monitoring(self, data: np.ndarray, **kwargs) -> Dict[str, Any]:
        """Fit with performance monitoring and error handling"""
        start_time = time.time()
        
        try:
            logger.info(f"Starting {self.name} algorithm", 
                       data_shape=data.shape, 
                       params=self.params)
            
            # Validate input
            self._validate_input(data)
            
            # Run algorithm
            self.graph = self.fit(data, **kwargs)
            
            # Calculate execution time
            self.execution_time = time.time() - start_time
            
            # Log performance
            log_performance(
                operation=f"{self.name}_fit",
                duration_ms=self.execution_time * 1000,
                metadata={
                    "n_samples": data.shape[0],
                    "n_variables": data.shape[1],
                    "n_edges": int(np.sum(self.graph != 0))
                }
            )
            
            return {
                "graph": self.graph,
                "execution_time": self.execution_time,
                "n_edges": int(np.sum(self.graph != 0)),
                "algorithm": self.name
            }
            
        except Exception as e:
            logger.error(f"Error in {self.name}", error=str(e), exc_info=True)
            raise
    
    def _validate_input(self, data: np.ndarray):
        """Validate input data"""
        if not isinstance(data, np.ndarray):
            raise TypeError("Data must be a numpy array")
        
        if data.ndim != 2:
            raise ValueError("Data must be 2-dimensional")
        
        if np.any(np.isnan(data)):
            raise ValueError("Data contains NaN values")
        
        if np.any(np.isinf(data)):
            raise ValueError("Data contains infinite values")
    
    def get_graph(self) -> Optional[np.ndarray]:
        """Get the learned causal graph"""
        return self.graph
    
    def get_edges(self) -> list:
        """Get list of edges in the graph"""
        if self.graph is None:
            return []
        
        edges = []
        n_vars = self.graph.shape[0]
        for i in range(n_vars):
            for j in range(n_vars):
                if self.graph[i, j] != 0:
                    edges.append((i, j, float(self.graph[i, j])))
        return edges
