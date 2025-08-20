act:
	@echo workout_api\workoutapi\Scripts\activate

run:
	@uvicorn workout_api.main:app --reload

create-migrations:
	@$(PYTHONPATH_SETTER) alembic -c workout_api/alembic.ini revision --autogenerate -m $(d)

run-migrations:
	@$(PYTHONPATH_SETTER) alembic -c workout_api/alembic.ini upgrade head


ifeq ($(OS),Windows_NT)
PYTHONPATH_SETTER = set PYTHONPATH=%CD% &&
else
PYTHONPATH_SETTER = PYTHONPATH=$$PYTHONPATH:$(shell pwd)
endif