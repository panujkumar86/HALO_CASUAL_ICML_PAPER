"""Dataset Management API Routes"""
from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("/datasets")
@limiter.limit("100/minute")
async def list_datasets(request: Request):
    """
    List available real-world datasets
    Following recommendations from the paper
    """
    return {
        "datasets": [
            {
                "name": "sachs",
                "domain": "biology",
                "description": "Flow cytometry protein signaling data",
                "n_variables": 11,
                "n_samples": 7466,
                "has_interventions": True
            },
            {
                "name": "dream4",
                "domain": "biology",
                "description": "Gene regulatory network challenge data",
                "n_variables": 100,
                "has_interventions": True
            },
            {
                "name": "fmri_sim",
                "domain": "neuroscience",
                "description": "Simulated fMRI data",
                "n_variables": 50,
                "has_cycles": True
            }
        ]
    }
