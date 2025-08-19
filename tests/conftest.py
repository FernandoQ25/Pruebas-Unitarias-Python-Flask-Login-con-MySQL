import os
import sys
import pytest

# Asegurar que la carpeta src esté en sys.path para que 'import app' funcione
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

# Importamos tu app Flask tal como está en app.py
from app import app, csrf, login_manager_app
from models.ModelUser import ModelUser
from models.entities.User import User

@pytest.fixture(scope="session", autouse=True)
def _setup_env():
    os.environ.setdefault("FLASK_ENV", "testing")
    os.environ.setdefault("TESTING", "1")
    yield

@pytest.fixture()
def test_app():
    # Config de testing y sin CSRF para poder postear el form sin token
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="test-secret-key"
    )

    # Asegurar que Flask-Login redirige a la vista 'login' (evita 401)
    login_manager_app.login_view = 'login'

    # Stub por defecto para evitar conexión real a MySQL durante tests.
    # Devuelve None por defecto; tests individuales pueden parchearlo.
    ModelUser.get_by_id = classmethod(lambda cls, db, id: None)

    yield app

@pytest.fixture()
def client(test_app):
    return test_app.test_client()

@pytest.fixture()
def make_user():
    """Crea un User de tu entidad real para usar en mocks."""
    def _mk(user_id=1, username="FERNANDO", password_ok=True):
        # Tu User espera: User(id, username, password)
        # En tu app, validas con logged_user.password como booleano
        u = User(user_id, username, "dummy")
        # Forzamos el flag que usa tu app: if logged_user.password:
        u.password = bool(password_ok)
        return u
    return _mk
