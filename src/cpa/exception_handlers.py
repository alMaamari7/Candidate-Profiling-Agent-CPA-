from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from cpa.services.auth_execptions import EmailAlreadyExistsError, PasswordsDoNotMatchError


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(EmailAlreadyExistsError)
    async def email_already_exists_handler(
        request: Request,
        exc: EmailAlreadyExistsError,
    )-> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )


    @app.exception_handler(PasswordsDoNotMatchError)
    async def passwords_do_not_match_handler(
        request: Request,
        exc: PasswordsDoNotMatchError,
    )-> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )