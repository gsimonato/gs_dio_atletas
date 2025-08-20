from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Body, status, HTTPException, Query, Depends
from typing import Optional
from workout_api.atleta.schemas import AtletaIn, AtletaOut, AtletaUpdate, AtletaResumo
from workout_api.atleta.models import AtletaModel
from workout_api.categoria.models import CategoriaModel
from workout_api.centro_treinamento.models import CentroTreinamentoModel
from workout_api.contrib.errors import WorkoutIntegrityError
from pydantic import UUID4 
from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from workout_api.contrib.schemas import PaginatedResponse, PaginationParams

def get_pagination_params(
    page: int = Query(1, ge=1, description="Número da página"),
    size: int = Query(50, ge=1, le=100, description="Itens por página")
) -> PaginationParams:
    """Dependency para parâmetros de paginação"""
    return PaginationParams(page=page, size=size)

router = APIRouter()

@router.get('/',
            status_code=status.HTTP_200_OK,
            summary="Consultar todos os atletas",
            response_model=list[AtletaOut]
            )
async def lista_atletas(
    db_session: DatabaseDependency,
    nome: Optional[str] = Query(None, description="Filtrar por nome"),
    cpf: Optional[str] = Query(None, description="Filtrar por CPF")
) -> list[AtletaOut]:
    query_stmt = select(AtletaModel)
    if nome is not None and nome.strip():
        query_stmt = query_stmt.filter(AtletaModel.nome.ilike(f"%{nome}%"))
    if cpf is not None and cpf.strip():
        query_stmt = query_stmt.filter(AtletaModel.cpf == cpf)
    result = await db_session.execute(query_stmt)
    atletas = result.scalars().all()
    return [AtletaOut.model_validate(atleta) for atleta in atletas]

@router.get('/pag/',
    status_code=status.HTTP_200_OK,
    summary="Consultar atletas com paginação",
    response_model=PaginatedResponse[AtletaOut],
)
async def query_atletas_resumo_paginado(
    db_session: DatabaseDependency,
    pagination: PaginationParams = Depends(get_pagination_params),
    nome: Optional[str] = Query(None, description="Filtrar por nome"),
    cpf: Optional[str] = Query(None, description="Filtrar por CPF")
) -> PaginatedResponse[AtletaOut]:
    base_query = select(AtletaModel).options(
        selectinload(AtletaModel.categoria),
        selectinload(AtletaModel.centro_treinamento)
    )
    count_query = select(func.count(AtletaModel.id))
    
    # Aplicar filtros em ambas as queries
    if nome:
        nome_filter = AtletaModel.nome.ilike(f"%{nome}%")
        base_query = base_query.filter(nome_filter)
        count_query = count_query.filter(nome_filter)
    
    if cpf:
        cpf_filter = AtletaModel.cpf == cpf
        base_query = base_query.filter(cpf_filter)
        count_query = count_query.filter(cpf_filter)
    
    # Executar contagem total
    total_result = await db_session.execute(count_query)
    total = total_result.scalar()

    # Calcular total de páginas
    total_pages = ((total - 1) // pagination.size + 1) if total else 1
    if pagination.page > total_pages:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"A página {pagination.page} não existe. Total de páginas: {total_pages}."
        )

    # Aplicar paginação à query principal
    paginated_query = base_query.offset(pagination.offset).limit(pagination.size)

    # Executar query paginada
    result = await db_session.execute(paginated_query)
    atletas = result.scalars().all()
    
    # Converter para schema de saída
    atletas_out = [AtletaOut.model_validate(atleta) for atleta in atletas]

    # Retornar resposta paginada
    return PaginatedResponse.create(
        items=atletas_out,
        total=total,
        page=pagination.page,
        size=pagination.size
    )


@router.post('/',
        status_code=status.HTTP_201_CREATED,
        summary="Criar novo atleta",
        response_model=AtletaOut,
        )
async def post(
        db_session: DatabaseDependency, 
        atleta_in: AtletaIn=Body(...)
) -> AtletaOut:
    error = False
    #   TRATAMENTO DE ERRO - PRÉVIO - CATEGORIA
    categoria_nome = atleta_in.categoria.nome
    categoria = (await db_session.execute(select(CategoriaModel).
                                         filter_by(nome=categoria_nome))).scalars().first()
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Categoria não encontrada."
        )
    #   TRATAMENTO DE ERRO - PRÉVIO - CENTRO DE TREINAMENTO
    centro_treinamento_nome = atleta_in.centro_treinamento.nome
    centro_treinamento = (await db_session.execute(select(CentroTreinamentoModel).
                                         filter_by(nome=centro_treinamento_nome))).scalars().first()
    if not centro_treinamento:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Centro de treinamento não encontrado."
        )
    #   TRATAMENTO DE ERRO - PRÉVIO - CPF CADASTRADO
    if atleta_in.cpf:
        atleta_existente = (await db_session.execute(select(AtletaModel).
            filter_by(cpf=atleta_in.cpf))).scalars().first()
        if atleta_existente:
            raise WorkoutIntegrityError(detail=f"Já existe um atleta com o CPF {atleta_in.cpf}.")
    
    try:
        atleta_out = AtletaOut(id=uuid4(), created_at=datetime.utcnow(), **atleta_in.model_dump())
        atleta_model = AtletaModel(**atleta_out.model_dump(exclude={'categoria', 'centro_treinamento'}))
        atleta_model.categoria_id = categoria.pk_id
        atleta_model.centro_treinamento_id = centro_treinamento.pk_id
        db_session.add(atleta_model)
        await db_session.commit()
    except Exception:               #   TRATAMENTO DE ERRO - OUTROS
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro ao inserir os dados no banco."
        )
    return atleta_out

@router.get('/resumo/',
            status_code=status.HTTP_200_OK,
            summary="Consultar todos os atletas - resumo",
            response_model=list[AtletaResumo]
            )
async def list_resumo(db_session: DatabaseDependency) -> list[AtletaResumo]:
    # Query otimizada com JOIN
    query_stmt = select(
        AtletaModel.nome,
        CategoriaModel.nome.label('categoria_nome'),
        CentroTreinamentoModel.nome.label('centro_nome')
    ).select_from(AtletaModel).join(
        CategoriaModel, AtletaModel.categoria_id == CategoriaModel.pk_id
    ).join(
        CentroTreinamentoModel, AtletaModel.centro_treinamento_id == CentroTreinamentoModel.pk_id
    )
    
    result = await db_session.execute(query_stmt)
    rows = result.all()
    
    return [
        AtletaResumo(
            nome=row.nome,
            categoria=row.categoria_nome,  # String simples
            centro_treinamento=row.centro_nome  # String simples
        )
        for row in rows
    ]

@router.get('/{id}',
        status_code=status.HTTP_200_OK,
        summary="Consultar um atleta pelo id",
        response_model=AtletaOut,
        )
async def query(id:UUID4, db_session: DatabaseDependency) -> list[AtletaOut]:
    atleta: AtletaOut = (await db_session.execute(select(AtletaModel).filter_by(id=id))).scalars().first()
    if not atleta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com id {id} não encontrado."
        )
    return AtletaOut.model_validate(atleta)

@router.patch('/{id}',
        status_code=status.HTTP_201_CREATED,
        summary="Editar um atleta pelo id",
        response_model=AtletaOut,
        )
async def query(id:UUID4, db_session: DatabaseDependency, 
                atleta_up: AtletaUpdate = Body(...)) -> list[AtletaOut]:
    atleta: AtletaOut = (await db_session.execute(\
        select(AtletaModel).filter_by(id=id))).scalars().first()
    if not atleta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com id {id} não encontrado."
        )
    atleta_update = atleta_up.model_dump(exclude_unset=True)
    for key, value in atleta_update.items():
        setattr(atleta, key, value)

    await db_session.commit()
    await db_session.refresh(atleta)
    
    return AtletaOut.model_validate(atleta)

@router.delete('/{id}',
        status_code=status.HTTP_204_NO_CONTENT,
        summary="Deletar um atleta pelo id",
        )
async def query(id:UUID4, db_session: DatabaseDependency) -> None:
    atleta: AtletaOut = (await db_session.execute(\
        select(AtletaModel).filter_by(id=id))).scalars().first()
    if not atleta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com id {id} não encontrado."
        )
    await db_session.delete(atleta)
    await db_session.commit()