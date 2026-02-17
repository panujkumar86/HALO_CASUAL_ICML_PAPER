"""PC Algorithm Implementation"""
import numpy as np
from causallearn.search.ConstraintBased.PC import pc
from causallearn.utils.cit import fisherz
from src.algorithms.base import CausalDiscoveryAlgorithm


class PCAlgorithm(CausalDiscoveryAlgorithm):
    """
    PC (Peter-Clark) Algorithm for causal discovery
    Constraint-based method using conditional independence tests
    """
    
    def __init__(self, alpha: float = 0.05, indep_test: str = "fisherz", **kwargs):
        """
        Initialize PC algorithm
        
        Args:
            alpha: Significance level for independence tests
            indep_test: Independence test method ('fisherz', 'chisq', 'gsq')
        """
        super().__init__(name="PC", alpha=alpha, indep_test=indep_test, **kwargs)
        self.alpha = alpha
        self.indep_test = indep_test
    
    def fit(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """
        Run PC algorithm
        
        Args:
            data: Input data matrix (n_samples, n_variables)
            
        Returns:
            Adjacency matrix of the learned CPDAG
        """
        # Select independence test
        if self.indep_test == "fisherz":
            cit = fisherz
        else:
            raise ValueError(f"Unsupported independence test: {self.indep_test}")
        
        # Run PC algorithm
        cg = pc(
            data,
            alpha=self.alpha,
            indep_test=cit,
            stable=True,  # Use stable PC for better performance
            uc_rule=0,    # Use original UC rule
            uc_priority=2  # Priority for unshielded colliders
        )
        
        # Extract adjacency matrix
        graph = cg.G.graph
        
        return graph
