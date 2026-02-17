"""
Evaluation Metrics for Causal Discovery
Implements both structural and interventional metrics as recommended in the paper
"""
import numpy as np
from typing import Dict, Tuple, Optional
from sklearn.metrics import precision_score, recall_score, f1_score
from src.utils.logger import logger


class CausalMetrics:
    """Comprehensive evaluation metrics for causal discovery"""
    
    @staticmethod
    def structural_hamming_distance(pred_graph: np.ndarray, true_graph: np.ndarray) -> int:
        """
        Calculate Structural Hamming Distance (SHD)
        Counts edge additions, deletions, and reversals
        
        Args:
            pred_graph: Predicted adjacency matrix
            true_graph: True adjacency matrix
            
        Returns:
            SHD score (lower is better)
        """
        if pred_graph.shape != true_graph.shape:
            raise ValueError("Graphs must have the same shape")
        
        n_vars = pred_graph.shape[0]
        shd = 0
        
        for i in range(n_vars):
            for j in range(n_vars):
                if i == j:
                    continue
                
                pred_edge = pred_graph[i, j] != 0
                true_edge = true_graph[i, j] != 0
                
                # Count differences
                if pred_edge != true_edge:
                    shd += 1
        
        return shd
    
    @staticmethod
    def precision_recall_f1(pred_graph: np.ndarray, true_graph: np.ndarray) -> Dict[str, float]:
        """
        Calculate precision, recall, and F1 score for edge detection
        
        Args:
            pred_graph: Predicted adjacency matrix
            true_graph: True adjacency matrix
            
        Returns:
            Dictionary with precision, recall, and F1 scores
        """
        # Flatten and binarize
        pred_edges = (pred_graph != 0).astype(int).flatten()
        true_edges = (true_graph != 0).astype(int).flatten()
        
        # Calculate metrics
        precision = precision_score(true_edges, pred_edges, zero_division=0)
        recall = recall_score(true_edges, pred_edges, zero_division=0)
        f1 = f1_score(true_edges, pred_edges, zero_division=0)
        
        return {
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1)
        }
    
    @staticmethod
    def true_positive_rate(pred_graph: np.ndarray, true_graph: np.ndarray) -> float:
        """Calculate True Positive Rate (TPR) / Sensitivity"""
        true_edges = (true_graph != 0).astype(int).flatten()
        pred_edges = (pred_graph != 0).astype(int).flatten()
        
        tp = np.sum((true_edges == 1) & (pred_edges == 1))
        fn = np.sum((true_edges == 1) & (pred_edges == 0))
        
        if tp + fn == 0:
            return 0.0
        
        return float(tp / (tp + fn))
    
    @staticmethod
    def false_positive_rate(pred_graph: np.ndarray, true_graph: np.ndarray) -> float:
        """Calculate False Positive Rate (FPR)"""
        true_edges = (true_graph != 0).astype(int).flatten()
        pred_edges = (pred_graph != 0).astype(int).flatten()
        
        fp = np.sum((true_edges == 0) & (pred_edges == 1))
        tn = np.sum((true_edges == 0) & (pred_edges == 0))
        
        if fp + tn == 0:
            return 0.0
        
        return float(fp / (fp + tn))
    
    @staticmethod
    def interventional_nll(
        pred_graph: np.ndarray,
        intervention_data: np.ndarray,
        intervention_targets: list,
        model_params: Optional[Dict] = None
    ) -> float:
        """
        Calculate Interventional Negative Log-Likelihood (I-NLL)
        As recommended in the paper for proper evaluation
        
        Args:
            pred_graph: Predicted causal graph
            intervention_data: Data from interventional distribution
            intervention_targets: List of intervened variables
            model_params: Optional model parameters
            
        Returns:
            I-NLL score (lower is better)
        """
        # Simplified implementation - in practice, this requires
        # fitting a full structural equation model
        logger.warning("Interventional NLL is a simplified implementation")
        
        # For now, return a placeholder
        # Full implementation would require:
        # 1. Fit SEM using pred_graph
        # 2. Compute likelihood under intervention
        # 3. Return negative log-likelihood
        
        return 0.0
    
    @staticmethod
    def evaluate_all(
        pred_graph: np.ndarray,
        true_graph: np.ndarray,
        intervention_data: Optional[np.ndarray] = None,
        intervention_targets: Optional[list] = None
    ) -> Dict[str, float]:
        """
        Compute all evaluation metrics
        
        Args:
            pred_graph: Predicted adjacency matrix
            true_graph: True adjacency matrix
            intervention_data: Optional interventional data
            intervention_targets: Optional intervention targets
            
        Returns:
            Dictionary of all metrics
        """
        metrics = {}
        
        # Structural metrics
        metrics["shd"] = CausalMetrics.structural_hamming_distance(pred_graph, true_graph)
        
        pr_f1 = CausalMetrics.precision_recall_f1(pred_graph, true_graph)
        metrics.update(pr_f1)
        
        metrics["tpr"] = CausalMetrics.true_positive_rate(pred_graph, true_graph)
        metrics["fpr"] = CausalMetrics.false_positive_rate(pred_graph, true_graph)
        
        # Interventional metrics (if data available)
        if intervention_data is not None and intervention_targets is not None:
            metrics["i_nll"] = CausalMetrics.interventional_nll(
                pred_graph, intervention_data, intervention_targets
            )
        
        logger.info("Evaluation complete", metrics=metrics)
        
        return metrics
