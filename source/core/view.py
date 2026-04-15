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
from source.support.helpers import format_date, format_date_full, format_date_short, is_past_date, csrf_input


class View:
    def __init__(self, path: str = CONF_VIEW_PATH) -> None:
        self._engine = Environment(
            loader=FileSystemLoader(path),
            autoescape=select_autoescape(["html", "j2"])
        )
        self._config_env()

    def render(self, template_name: str, data: dict = None):
        return self._engine.get_template(template_name).render(**(data or {}))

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
            "is_past_date": is_past_date,
            "csrf_input": csrf_input,
        })

        self._engine.filters["format_date"] = format_date
        self._engine.filters["format_date_full"] = format_date_full
        self._engine.filters["format_date_short"] = format_date_short