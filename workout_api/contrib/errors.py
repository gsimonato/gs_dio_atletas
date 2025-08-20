from fastapi import HTTPException, status

class WorkoutIntegrityError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_303_SEE_OTHER,
            detail=detail
        )
