from uuid import uuid4
from fastapi import APIRouter, Body, status, HTTPException
from workout_api.centro_treinamento.schemas import CentroTreinamentoIn, CentroTreinamentoOut
from workout_api.centro_treinamento.models import CentroTreinamentoModel
from pydantic import UUID4
from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy import select
from workout_api.contrib.errors import WorkoutIntegrityError

router = APIRouter()

@router.post(
        '/',
        status_code=status.HTTP_201_CREATED,
        summary="Criar novo centro de treinamento",
        response_model=CentroTreinamentoOut,
        )
async def post(
        db_session: DatabaseDependency, 
        centro_treinamento_in: CentroTreinamentoIn=Body(...)
) -> CentroTreinamentoOut:
    #   TRATAMENTO DE ERRO - PRÉVIO - NOME CADASTRADO
    if centro_treinamento_in.nome:
        centro_treinamento_existente = (await db_session.execute(select(CentroTreinamentoModel).
            filter_by(nome=centro_treinamento_in.nome))).scalars().first()
        if centro_treinamento_existente:
            raise WorkoutIntegrityError(detail=f"Já existe um centro de treinamento com o nome {centro_treinamento_in.nome}.")
    centro_treinamento_out = CentroTreinamentoOut(id=uuid4(), **centro_treinamento_in.model_dump())
    centro_treinamento_model = CentroTreinamentoModel(**centro_treinamento_out.model_dump())
    db_session.add(centro_treinamento_model)
    await db_session.commit()
    return centro_treinamento_out

@router.get(
        '/',
        status_code=status.HTTP_200_OK,
        summary="Consultar todos os centros de treinamento",
        response_model=list[CentroTreinamentoOut],
        )
async def query(db_session: DatabaseDependency) -> list[CentroTreinamentoOut]:
    categorias: list[CentroTreinamentoOut] = (
        await db_session.execute(select(CentroTreinamentoModel))).scalars().all()
    return categorias

@router.get(
        '/{id}',
        status_code=status.HTTP_200_OK,
        summary="Consultar um centro de treinamento pelo id",
        response_model=CentroTreinamentoOut,
        )
async def query(id:UUID4, db_session: DatabaseDependency) -> list[CentroTreinamentoOut]:
    categoria: CentroTreinamentoOut = (await db_session.execute(\
        select(CentroTreinamentoModel).filter_by(id=id))).scalars().first()
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Centro de treinamento com id {id} não encontrado."
        )
    return categoria