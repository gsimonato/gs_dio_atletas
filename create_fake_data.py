import asyncio
import random
from faker import Faker
from workout_api.categoria.models import CategoriaModel
from workout_api.centro_treinamento.models import CentroTreinamentoModel
from workout_api.atleta.models import AtletaModel
from workout_api.contrib.database import assyc_session
from sqlalchemy.ext.asyncio import AsyncSession

fake = Faker()

async def seed():
    async with assyc_session() as session:  # type: AsyncSession
        # 1. Create 5 categorias
        categorias = []
        for _ in range(5):
            categoria = CategoriaModel(nome=fake.word()[:10])
            session.add(categoria)
            categorias.append(categoria)

        # 2. Create 5 centros de treinamento
        centros = []
        for _ in range(19):
            centro = CentroTreinamentoModel(
                nome=fake.company()[:20],
                endereco=fake.address().replace('\n', ' ')[:30],
                proprietario=fake.name()[:20]
            )
            session.add(centro)
            centros.append(centro)

        await session.flush()  # Assign IDs

        # 3. Create 50 atletas
        for _ in range(350):
            atleta = AtletaModel(
                nome=fake.name()[:50],
                cpf=str(fake.unique.random_number(digits=11, fix_len=True)),
                idade=fake.random_int(min=18, max=40),
                peso=round(random.uniform(60, 100), 2),
                altura=round(random.uniform(1.5, 2.0), 2),
                sexo=fake.random_element(elements=('M', 'F')),
                categoria_id=fake.random_element(categorias).pk_id,
                centro_treinamento_id=fake.random_element(centros).pk_id
            )
            session.add(atleta)

        await session.commit()
        print('Database seeded!')

if __name__ == '__main__':
    asyncio.run(seed())