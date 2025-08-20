from uuid import uuid4
from fastapi import APIRouter, Body, status, HTTPException
from workout_api.categoria.schemas import CategoriaIn, CategoriaOut
from workout_api.categoria.models import CategoriaModel
from pydantic import UUID4
from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy import select
from workout_api.contrib.errors import WorkoutIntegrityError

router = APIRouter()

@router.post(
        '/',
        status_code=status.HTTP_201_CREATED,
        summary="Criar nova categoria",
        response_model=CategoriaOut,
        )
async def post(
        db_session: DatabaseDependency, 
        categoria_in: CategoriaIn=Body(...)
) -> CategoriaOut:
    #   TRATAMENTO DE ERRO - PRÉVIO - NOME CADASTRADO
    if categoria_in.nome:
        categoria_existente = (await db_session.execute(select(CategoriaModel).
            filter_by(nome=categoria_in.nome))).scalars().first()
        if categoria_existente:
            raise WorkoutIntegrityError(detail=f"Já existe uma categoria com o nome {categoria_in.nome}.")
    categoria_out = CategoriaOut(id=uuid4(), **categoria_in.model_dump())
    categoria_model = CategoriaModel(**categoria_out.model_dump())
    db_session.add(categoria_model)
    await db_session.commit()
    return categoria_out

@router.get(
        '/',
        status_code=status.HTTP_200_OK,
        summary="Consultar todas as categorias",
        response_model=list[CategoriaOut],
        )
async def query(db_session: DatabaseDependency) -> list[CategoriaOut]:
    categorias: list[CategoriaOut] = (await db_session.execute(select(CategoriaModel))).scalars().all()
    return categorias

@router.get(
        '/{id}',
        status_code=status.HTTP_200_OK,
        summary="Consultar uma categoria pelo id",
        response_model=CategoriaOut,
        )
async def query(id:UUID4, db_session: DatabaseDependency) -> list[CategoriaOut]:
    categoria: CategoriaOut = (await db_session.execute(\
        select(CategoriaModel).filter_by(id=id))).scalars().first()
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Categoria com id {id} não encontrada."
        )
    return categoria