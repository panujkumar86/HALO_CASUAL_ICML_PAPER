"""Evaluation API Routes"""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
from slowapi import Limiter
from slowapi.util import get_remote_address

from src.evaluation.metrics import CausalMetrics
from src.utils.security import verify_api_key
from src.utils.logger import logger

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class EvaluationRequest(BaseModel):
    """Request model for evaluation"""
    predicted_graph: List[List[float]]
    true_graph: List[List[float]]
    intervention_data: Optional[List[List[float]]] = None
    intervention_targets: Optional[List[int]] = None


@router.post("/evaluate")
@limiter.limit("60/minute")
async def evaluate_discovery(
    request: Request,
    eval_request: EvaluationRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Evaluate causal discovery results
    
    Implements both structural and interventional metrics
    as recommended in the paper
    """
    try:
        pred_graph = np.array(eval_request.predicted_graph)
        true_graph = np.array(eval_request.true_graph)
        
        if pred_graph.shape != true_graph.shape:
            raise HTTPException(
                status_code=400,
                detail="Predicted and true graphs must have the same shape"
            )
        
        # Convert intervention data if provided
        intervention_data = None
        if eval_request.intervention_data:
            intervention_data = np.array(eval_request.intervention_data)
        
        # Compute metrics
        metrics = CausalMetrics.evaluate_all(
            pred_graph,
            true_graph,
            intervention_data,
            eval_request.intervention_targets
        )
        
        logger.info("Evaluation complete", metrics=metrics)
        
        return {
            "metrics": metrics,
            "recommendation": _get_recommendation(metrics)
        }
        
    except Exception as e:
        logger.error("Evaluation error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def _get_recommendation(metrics: dict) -> str:
    """Provide recommendation based on metrics"""
    if metrics["f1_score"] > 0.8:
        return "Excellent performance"
    elif metrics["f1_score"] > 0.6:
        return "Good performance"
    elif metrics["f1_score"] > 0.4:
        return "Moderate performance - consider tuning parameters"
    else:
        return "Poor performance - try different algorithm or check data quality"
