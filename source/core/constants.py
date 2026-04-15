import os


# -- TABLE NAMES --
USERS_TABLE = os.getenv("USERS_TABLE")
EVENTS_TABLE = os.getenv("EVENTS_TABLE")
SUBSCRIPTIONS_TABLE = os.getenv("SUBSCRIPTIONS_TABLE")
SESSIONS_TABLE = os.getenv("SESSIONS_TABLE")

# --- COGNITO ENVS ---
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
COGNITO_USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID")

# --- APP CONFIG INFO ---
CONF_SITE_NAME = "Ingressei"
CONF_SITE_TITLE = "Crie, gerencie e participe de eventos com poucos cliques."
CONF_SITE_ADDR_STREET = "Pátio Marques"
CONF_SITE_ADDR_NUMBER = "12"
CONF_SITE_ADDR_COMPLEMENT = "Conjunto Floramar"
CONF_SITE_ADDR_CITY = "Rios"
CONF_SITE_ADDR_STATE = "Roraima"
CONF_SITE_ADDR_ZIPCODE = "46238-755"

# --- VIEW ---
__DIR__ = os.path.dirname(os.path.abspath(__file__))
CONF_VIEW_PATH = os.path.join(__DIR__, "../../shared/views")
CONF_THEMES_PATH = os.path.join(__DIR__, "../../themes")

# --- MAIL ---
CONF_MAIL_SENDER = {
    "name": "Contato " + CONF_SITE_NAME,
    "address": "kaueslim@gmail.com"
}

MAIL_QUEUE_URL = os.getenv("MAIL_QUEUE_URL")

# --- UPLOADS ---
S3_BUCKET = os.getenv("S3_BUCKET")
