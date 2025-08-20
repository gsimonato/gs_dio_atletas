from fastapi import APIRouter, status
from workout_api.atleta.controller import router as atleta
from workout_api.categoria.controller import router as categoria
from workout_api.centro_treinamento.controller import router as centro_treinamento

api_router = APIRouter()
api_router.include_router(atleta, prefix='/atletas', tags=["atletas"])
api_router.include_router(categoria, prefix='/categoria', tags=["categorias"])
api_router.include_router(centro_treinamento, prefix='/ct', tags=["centro_treinamento"])

