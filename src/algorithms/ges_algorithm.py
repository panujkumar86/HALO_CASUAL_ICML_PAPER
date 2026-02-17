"""GES Algorithm Implementation"""
import numpy as np
from causallearn.search.ScoreBased.GES import ges
from src.algorithms.base import CausalDiscoveryAlgorithm


class GESAlgorithm(CausalDiscoveryAlgorithm):
    """
    GES (Greedy Equivalence Search) Algorithm
    Score-based method for causal discovery
    """
    
    def __init__(self, score_func: str = "local_score_BIC", **kwargs):
        """
        Initialize GES algorithm
        
        Args:
            score_func: Scoring function ('local_score_BIC', 'local_score_BDeu')
        """
        super().__init__(name="GES", score_func=score_func, **kwargs)
        self.score_func = score_func
    
    def fit(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """
        Run GES algorithm
        
        Args:
            data: Input data matrix (n_samples, n_variables)
            
        Returns:
            Adjacency matrix of the learned CPDAG
        """
        # Run GES algorithm
        record = ges(
            data,
            score_func=self.score_func,
            maxP=None,  # No limit on parents
            parameters=None
        )
        
        # Extract adjacency matrix
        graph = record['G'].graph
        
        return graph
