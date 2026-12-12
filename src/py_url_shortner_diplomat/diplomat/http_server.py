from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from py_url_shortner_diplomat import config
from py_url_shortner_diplomat.adapters import link as adapters_link
from py_url_shortner_diplomat.controllers import link as controllers_link
from py_url_shortner_diplomat.models import errors as models_errors
from py_url_shortner_diplomat.wire.in_ import link as wire_in_link


def create_app(repo) -> FastAPI:
    app = FastAPI()

    def get_repo():
        return repo

    @app.post("/links", status_code=201)
    async def create_link_endpoint(
        body: wire_in_link.CreateLinkRequest,
        repo=Depends(get_repo),
    ):
        try:
            url = adapters_link.create_request_to_url(body)
            link = controllers_link.create_short_link(url, repo)
            return adapters_link.link_to_link_response(link, config.BASE_URL)

        except models_errors.InvalidUrlError as e:
            raise HTTPException(status_code=422, detail=str(e)) from e

        except RuntimeError as e:
            raise HTTPException(status_code=500, detail=str(e)) from e

    @app.get("/{code}")
    def redirect_to_target(code: str, repo=Depends(get_repo)):
        try:
            link = controllers_link.get_short_link(code, repo)
            return RedirectResponse(url=str(link.target_url), status_code=302)
        except models_errors.LinkNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e)) from e

    return app
