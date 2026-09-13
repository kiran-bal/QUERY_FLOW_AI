import httpx
from fastapi import APIRouter, HTTPException

from app.core.config import get_settings

router = APIRouter(prefix="/models", tags=["models"])


@router.get("")
async def get_models():
    """Get available models from config"""
    settings = get_settings()
    return {
        "models": settings.models,
        "default_model": settings.default_model
    }

@router.get("/ollama/check")
async def check_ollama_availability():
    """Check if Ollama service is running"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                return {"available": True, "message": "Ollama service is running"}
            else:
                return {"available": False, "message": "Ollama service responded with error"}
    except Exception as e:
        return {"available": False, "message": f"Ollama service not available: {str(e)}"}



@router.get("/ollama/list")
async def get_ollama_models():
    """Get list of available Ollama models"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = []
                for model in data.get("models", []):
                    models.append({
                        "id": f"ollama:{model['name']}",
                        "label": f"Ollama: {model['name']}",
                        "name": model['name'],
                        "size": model.get('size', 0),
                        "modified_at": model.get('modified_at', '')
                    })
                return {"models": models, "available": True}
            else:
                raise HTTPException(status_code=500, detail="Failed to fetch Ollama models")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama service not available: {str(e)}") from e


