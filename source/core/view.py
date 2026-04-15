from jinja2 import Environment, FileSystemLoader, select_autoescape

from source.core.constants import (
    CONF_VIEW_PATH,
    CONF_SITE_NAME,
    CONF_SITE_TITLE,
    CONF_SITE_ADDR_STREET,
    CONF_SITE_ADDR_NUMBER,
    CONF_SITE_ADDR_COMPLEMENT,
    CONF_SITE_ADDR_STATE,
    CONF_SITE_ADDR_CITY,
    CONF_SITE_ADDR_ZIPCODE
)


class View:
    def __init__(self, path: str = CONF_VIEW_PATH) -> None:
        self._engine = Environment(
            loader=FileSystemLoader(path),
            autoescape=select_autoescape(["html", "j2"])
        )
        self._config_env()

    def render(self, template_name: str, data: dict):
        return self._engine.get_template(template_name).render(**data)

    def _config_env(self):
        self._engine.globals.update({
            "CONF_SITE_NAME": CONF_SITE_NAME,
            "CONF_SITE_TITLE": CONF_SITE_TITLE,
            "CONF_SITE_ADDR_STREET": CONF_SITE_ADDR_STREET,
            "CONF_SITE_ADDR_NUMBER": CONF_SITE_ADDR_NUMBER,
            "CONF_SITE_ADDR_COMPLEMENT": CONF_SITE_ADDR_COMPLEMENT,
            "CONF_SITE_ADDR_CITY": CONF_SITE_ADDR_CITY,
            "CONF_SITE_ADDR_STATE": CONF_SITE_ADDR_STATE,
            "CONF_SITE_ADDR_ZIPCODE": CONF_SITE_ADDR_ZIPCODE,
        })