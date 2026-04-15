from router.contracts.http import Request

from source.core.constants import CONF_THEMES_PATH
from source.core.view import View


class Controller:
    def __init__(self, theme=CONF_THEMES_PATH) -> None:
        self._view = View(theme)

    def render(self, req: Request, template: str, data: dict = None):
        context = data or {}
        context["flash"] = getattr(req, "flash", None)
        return self._view.render(template, context)
