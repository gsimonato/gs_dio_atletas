from typing_extensions import Annotated
from pydantic import BaseModel, UUID4
from datetime import datetime
from pydantic import Field
from typing import Generic, TypeVar, List, Optional


class BaseSchema(BaseModel):
    class Config:
        extra = "forbid"
        from_attributes = True

class OutMixIn(BaseModel):
    id: Annotated[UUID4, Field(description='ID')]
    created_at: Annotated[datetime, Field(description='Data de criação')]



T = TypeVar('T')

class PaginationParams(BaseModel):
    """Parâmetros de paginação"""
    page: int = Field(default=1, ge=1, description="Número da página (inicia em 1)")
    size: int = Field(default=10, ge=1, le=100, description="Itens por página (máximo 100)")
    
    @property
    def offset(self) -> int:
        """Calcula o offset para a query"""
        return (self.page - 1) * self.size

class PaginatedResponse(BaseModel, Generic[T]):
    """Resposta paginada genérica"""
    items: List[T] = Field(description="Lista de itens da página atual")
    total: int = Field(description="Total de itens disponíveis")
    page: int = Field(description="Página atual")
    size: int = Field(description="Itens por página")
    pages: int = Field(description="Total de páginas")
    has_next: bool = Field(description="Indica se há próxima página")
    has_prev: bool = Field(description="Indica se há página anterior")
    
    @classmethod
    def create(
        cls,
        items: List[T],
        total: int,
        page: int,
        size: int
    ) -> "PaginatedResponse[T]":
        """Factory method para criar resposta paginada"""
        pages = (total + size - 1) // size  # Ceiling division
        
        return cls(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1
        )