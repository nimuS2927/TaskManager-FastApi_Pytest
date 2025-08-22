from fastapi import HTTPException

from shared.repo_mixins import RepoConflictError, RepoValidationError, RepoUnavailableError


def handle_repo_errors(exc: Exception):
    if isinstance(exc, RepoConflictError):
        raise HTTPException(status_code=409, detail="Resource already exists or violates constraint")
    elif isinstance(exc, RepoValidationError):
        raise HTTPException(status_code=400, detail="Invalid data")
    elif isinstance(exc, RepoUnavailableError):
        raise HTTPException(status_code=503, detail="Database unavailable")
    else:
        raise exc  # не известная ошибка


COMMON_RESPONSES = {
    400: {"description": "Invalid data"},
    404: {"description": "Resource not found"},
    409: {"description": "Resource already exists or violates constraint"},
    422: {"description": "Validation error"},
    503: {"description": "Database unavailable"},
}


def get_responses(codes: set[int] | list[int]) -> dict[int, dict]:
    return {code: COMMON_RESPONSES[code] for code in codes if code in COMMON_RESPONSES}

