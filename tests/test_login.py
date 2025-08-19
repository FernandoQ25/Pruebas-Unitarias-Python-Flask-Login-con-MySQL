import re
from unittest.mock import patch

# Tu login usa request.form['username'] y ['password']
# y hace: logged_user = ModelUser.login(db, user)

# ---------- Helpers ----------
def contains(text, pattern):
    return re.search(pattern.encode("utf-8"), text, re.IGNORECASE) is not None

import re
from unittest.mock import patch

# Tu login usa request.form['username'] y ['password']
# y hace: logged_user = ModelUser.login(db, user)

# ---------- Helpers ----------
def contains(text, pattern):
    return re.search(pattern.encode("utf-8"), text, re.IGNORECASE) is not None

# ---------- Tests ----------
def test_get_login_form(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"<form" in resp.data or b"login" in resp.data.lower()


@patch("models.ModelUser.ModelUser.login")
def test_post_login_ok(mock_login, client, make_user):
    # ModelUser.login devuelve User con password True  -> redirige a /home
    mock_login.return_value = make_user(user_id=1, username="FERNANDO", password_ok=True)

    resp = client.post("/login", data={"username": "FERNANDO", "password": "123456"}, follow_redirects=False)
    # Debe redirigir a /home
    assert resp.status_code in (302, 303)
    assert "/home" in resp.headers.get("Location", "")


@patch("models.ModelUser.ModelUser.login")
def test_post_login_invalid_password(mock_login, client, make_user):
    # Devuelve User con password False -> se queda en login con flash "Invalid password..."
    mock_login.return_value = make_user(password_ok=False)

    resp = client.post("/login", data={"username": "FERNANDO", "password": "mala"}, follow_redirects=True)
    assert resp.status_code == 200
    assert contains(resp.data, r"Invalid password")


@patch("models.ModelUser.ModelUser.login")
def test_post_login_user_not_found(mock_login, client):
    # Devuelve None -> flash "User not found..."
    mock_login.return_value = None

    resp = client.post("/login", data={"username": "NO_EXISTE", "password": "x"}, follow_redirects=True)
    assert resp.status_code == 200
    assert contains(resp.data, r"User not found")


def test_protected_requires_login(client):
    resp = client.get("/protected", follow_redirects=False)
    # Debe redirigir a /login
    assert resp.status_code in (302, 303)
    assert "/login" in resp.headers.get("Location", "")


@patch("models.ModelUser.ModelUser.login")
def test_protected_after_login(mock_login, client, make_user):
    # Logueamos primero
    mock_login.return_value = make_user(password_ok=True)
    # Cuando Flask-Login intenta cargar current_user, get_by_id se llama; parcheamos temporalmente
    from models.ModelUser import ModelUser
    ModelUser.get_by_id = classmethod(lambda cls, db, id: make_user(user_id=1, username="FERNANDO", password_ok=True))
    client.post("/login", data={"username": "FERNANDO", "password": "123456"}, follow_redirects=True)

    # Ahora sí podemos ver /protected
    resp = client.get("/protected", follow_redirects=True)
    assert resp.status_code == 200
    assert b"vista protegida" in resp.data.lower()  # coincide con tu texto en /protected


@patch("models.ModelUser.ModelUser.login")
def test_logout_redirects_to_login(mock_login, client, make_user):
    mock_login.return_value = make_user(password_ok=True)
    from models.ModelUser import ModelUser
    ModelUser.get_by_id = classmethod(lambda cls, db, id: make_user(user_id=1, username="FERNANDO", password_ok=True))
    client.post("/login", data={"username": "FERNANDO", "password": "123456"}, follow_redirects=True)

    resp = client.get("/logout", follow_redirects=False)
    assert resp.status_code in (302, 303)
    assert "/login" in resp.headers.get("Location", "")


@patch("models.ModelUser.ModelUser.login")
def test_campos_vacios_tratan_como_no_encontrado(mock_login, client):
    # Si envías strings vacíos, tu app intentará loguear igual; forzamos retorno None
    mock_login.return_value = None
    resp = client.post("/login", data={"username": "", "password": ""}, follow_redirects=True)
    assert resp.status_code == 200
    # Esperamos el mismo flash genérico
    assert b"User not found" in resp.data
