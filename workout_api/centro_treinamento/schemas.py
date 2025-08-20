from typing import Annotated
from pydantic import UUID4, Field
from workout_api.contrib.schemas import BaseSchema


class CentroTreinamentoIn(BaseSchema):
    nome: Annotated[str, Field (description='Nome do CT', example='CT King', max_length=20)]
    endereco: Annotated[str, Field (description='Endereco', example='Rua ABC, 123',
                                     max_length=30)]
    proprietario: Annotated[str, Field (description='Nome do proprietario', example='Jose Silva',
                                         max_length=20)]
class CentroTreinamentoOut(CentroTreinamentoIn):
    id: Annotated[UUID4, Field (description='ID do CT', example=1)]

class CentroTreinamentoAtleta(BaseSchema):
    nome: Annotated[str, Field (description='Nome do CT', example='CT King', max_length=20)]