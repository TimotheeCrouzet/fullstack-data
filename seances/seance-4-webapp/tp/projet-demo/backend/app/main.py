from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.routers import avis, auth, items, reservations

app = FastAPI(title="GearShare API", version="0.1.0")
app.include_router(auth.router)
app.include_router(items.router)
app.include_router(reservations.router)
app.include_router(avis.router)


@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(ForbiddenError)
def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": str(exc)})

@app.get("/health", tags=["monitoring"])
def health() -> dict[str, str]:
    return {"status": "ok"}
