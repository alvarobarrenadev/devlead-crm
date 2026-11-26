import os

from apps.core.tests.factories import PASSWORD


def save_screenshot(name, data):
    directory = os.environ.get("E2E_SCREENSHOTS")
    if directory:
        with open(os.path.join(directory, name), "wb") as handle:
            handle.write(data)


def login(page, base_url, username, password=PASSWORD):
    page.goto(f"{base_url}/login/")
    page.get_by_label("Usuario").fill(username)
    page.get_by_label("Contraseña", exact=True).fill(password)
    page.get_by_role("button", name="Entrar").click()


def logout(page):
    page.locator(".sidebar").get_by_role("button", name="Cerrar sesión").click()
