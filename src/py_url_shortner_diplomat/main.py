import os

from dotenv import load_dotenv

from py_url_shortner_diplomat import components
from py_url_shortner_diplomat.diplomat.http_server import create_app

load_dotenv()
ENV = os.getenv("ENV", "dev")

_repo = components.build_repo(ENV)

app = create_app(repo=_repo)
