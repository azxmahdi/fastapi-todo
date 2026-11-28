from fastapi import FastAPI
from fastapi_swagger import patch_fastapi

from account.routes.auth import router as account_auth_router
from account.routes.token import router as account_token_router
from common.exceptions import register_exception_handlers
from config.settings import settings
from todo.routes import router as todo_outer

app = FastAPI(docs_url=None, swagger_ui_oauth2_redirect_url=None, title=settings.APP_NAME)
patch_fastapi(app, docs_url="/swagger")


app.include_router(todo_outer)
app.include_router(account_auth_router)
app.include_router(account_token_router)


register_exception_handlers(app)
