# Workout API

A FastAPI-based RESTful API for managing athletes, training centers, and categories, with PostgreSQL and Alembic migrations.

## Features
- CRUD for Atletas (Athletes)
- CRUD for Centro de Treinamento (Training Centers)
- CRUD for Categorias (Categories)
- Filtering and searching endpoints for all entities
- Async SQLAlchemy ORM
- Alembic migrations
- Dockerized PostgreSQL database

## Project Structure
```
workout_api/
    atleta/                # Athlete models, schemas, controllers
    categorias/            # Category models, schemas, controllers
    centro_treinamento/    # Training center models, schemas, controllers
    contrib/               # Shared code (BaseModel, DB, etc)
    alembic/               # Alembic migrations
    alembic.ini            # Alembic config
    main.py                # FastAPI app entrypoint
    requirements.txt       # Python dependencies
    seed.py                # Script to populate DB with mock data
Makefile                   # Common dev commands
Dockerfile, docker-compose.yml # Docker setup
```

## Getting Started

### Prerequisites
- Python 3.11+
- Docker & Docker Compose

### Setup
1. **Clone the repository:**
   ```sh
   git clone <repo-url>
   cd gs_dio_atletas_api
   ```
2. **Start the database:**
   ```sh
   docker compose up -d
   ```
3. **Create and activate a virtual environment:**
   ```sh
   python -m venv workoutapi
   .\workoutapi\Scripts\activate  # Windows
   # or
   source workoutapi/bin/activate  # Linux/Mac
   ```
4. **Install dependencies:**
   ```sh
   pip install -r workout_api/requirements.txt
   ```
5. **Run Alembic migrations:**
   ```sh
   make run-migrations
   ```
6. **(Optional) Seed the database with mock data:**
   ```sh
   python -m workout_api.seed
   ```
7. **Start the API server:**
   ```sh
   make run
   # or
   uvicorn workout_api.main:app --reload
   ```

## Usage
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Example endpoints:
  - `GET /atletas/` — List/filter athletes
  - `POST /atletas/` — Create athlete
  - `PATCH /atletas/{id}` — Update athlete
  - `DELETE /atletas/{id}` — Delete athlete
  - `GET /categorias/` — List/filter categories
  - `POST /categorias/` — Create category
  - `PATCH /categorias/{id}` — Update category
  - `DELETE /categorias/{id}` — Delete category
  - `GET /centro_treinamento/` — List/filter training centers
  - `POST /centro_treinamento/` — Create training center
  - `PATCH /centro_treinamento/{id}` — Update training center
  - `DELETE /centro_treinamento/{id}` — Delete training center

## Environment Variables
Configure your database connection in `workout_api/configs/settings.py` or via environment variables as needed.

## Migrations
- Create new migration: `make create-migrations d="<message>"`
- Apply migrations: `make run-migrations`

## Testing
Add your tests in a `tests/` folder and run with your preferred test runner (pytest, unittest, etc).

## License
MIT
