"""Causal Discovery API Routes"""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, validator
from typing import Optional, List
import numpy as np
from slowapi import Limiter
from slowapi.util import get_remote_address

from src.algorithms.pc_algorithm import PCAlgorithm
from src.algorithms.ges_algorithm import GESAlgorithm
from src.utils.security import verify_api_key, validate_data_shape
from src.utils.logger import logger
from src.config.settings import settings

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class DiscoveryRequest(BaseModel):
    """Request model for causal discovery"""
    data: List[List[float]] = Field(..., description="Input data matrix")
    algorithm: str = Field(..., description="Algorithm name: 'pc' or 'ges'")
    alpha: Optional[float] = Field(0.05, description="Significance level for PC")
    score_func: Optional[str] = Field("local_score_BIC", description="Score function for GES")
    variable_names: Optional[List[str]] = Field(None, description="Variable names")
    
    @validator("algorithm")
    def validate_algorithm(cls, v):
        allowed = ["pc", "ges"]
        if v.lower() not in allowed:
            raise ValueError(f"Algorithm must be one of {allowed}")
        return v.lower()
    
    @validator("alpha")
    def validate_alpha(cls, v):
        if v is not None and (v <= 0 or v >= 1):
            raise ValueError("Alpha must be between 0 and 1")
        return v


class DiscoveryResponse(BaseModel):
    """Response model for causal discovery"""
    graph: List[List[float]]
    edges: List[tuple]
    n_edges: int
    execution_time: float
    algorithm: str
    variable_names: Optional[List[str]]


@router.post("/discover", response_model=DiscoveryResponse)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def discover_causal_structure(
    request: Request,
    discovery_request: DiscoveryRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Discover causal structure from data
    
    This endpoint implements causal discovery algorithms following
    best practices from "The Landscape of Causal Discovery Data" paper.
    
    Security features:
    - API key authentication
    - Rate limiting
    - Input validation
    - Data size limits
    """
    try:
        # Convert data to numpy array and validate
        data = np.array(discovery_request.data)
        data = validate_data_shape(
            data,
            max_vars=settings.MAX_VARIABLES,
            max_samples=settings.MAX_SAMPLES
        )
        
        logger.info(
            "Causal discovery request",
            algorithm=discovery_request.algorithm,
            data_shape=data.shape
        )
        
        # Select algorithm
        if discovery_request.algorithm == "pc":
            algorithm = PCAlgorithm(alpha=discovery_request.alpha)
        elif discovery_request.algorithm == "ges":
            algorithm = GESAlgorithm(score_func=discovery_request.score_func)
        else:
            raise HTTPException(status_code=400, detail="Invalid algorithm")
        
        # Run algorithm with monitoring
        result = algorithm.fit_with_monitoring(data)
        
        # Prepare response
        graph = result["graph"].tolist()
        edges = algorithm.get_edges()
        
        # Add variable names if provided
        if discovery_request.variable_names:
            if len(discovery_request.variable_names) != data.shape[1]:
                raise HTTPException(
                    status_code=400,
                    detail="Number of variable names must match data dimensions"
                )
            variable_names = discovery_request.variable_names
        else:
            variable_names = [f"X{i}" for i in range(data.shape[1])]
        
        return DiscoveryResponse(
            graph=graph,
            edges=edges,
            n_edges=result["n_edges"],
            execution_time=result["execution_time"],
            algorithm=result["algorithm"],
            variable_names=variable_names
        )
        
    except ValueError as e:
        logger.warning("Validation error", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error("Discovery error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/algorithms")
@limiter.limit("100/minute")
async def list_algorithms(request: Request):
    """List available causal discovery algorithms"""
    return {
        "algorithms": [
            {
                "name": "pc",
                "description": "PC (Peter-Clark) Algorithm - Constraint-based method",
                "parameters": {
                    "alpha": "Significance level (default: 0.05)"
                }
            },
            {
                "name": "ges",
                "description": "GES (Greedy Equivalence Search) - Score-based method",
                "parameters": {
                    "score_func": "Scoring function (default: local_score_BIC)"
                }
            }
        ]
    }
