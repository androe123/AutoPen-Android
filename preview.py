"""
Превью Android-версии АвтоРучки на компьютере (для правки кода в PyCharm).

Открывает app/src/main/assets/index.html в окне pywebview — так же, как
десктопная версия. Окно имеет ширину телефона, чтобы сразу видеть
мобильную вёрстку (mobile.css). Настройки хранятся отдельно от десктопной
версии, в папке %APPDATA%/АвтоРучка-Android-preview.
Запуск окна: python preview.py
Запуск демо в браузере: python preview.py --browser
"""
from pathlib import Path
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import webbrowser

import webview

ASSETS = Path(__file__).resolve().parent / "app" / "src" / "main" / "assets"


def data_dir():
    root = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(root, "АвтоРучка-Android-preview")
    os.makedirs(d, exist_ok=True)
    return d


def _read(name, default):
    path = os.path.join(data_dir(), name)
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write(name, payload):
    try:
        with open(os.path.join(data_dir(), name), "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        return True
    except Exception:
        return False


class PreviewApi:
    """То же API, что DesktopApi в app.py и AndroidBridge на телефоне."""

    def load_settings(self):
        return _read("settings.json", None)

    def save_settings(self, payload):
        return _write("settings.json", payload)

    def load_photos(self):
        return _read("photos.json", [])

    def save_photos(self, photos_list):
        return _write("photos.json", photos_list)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Запуск демо АвтоРучки")
    parser.add_argument(
        "--browser",
        action="store_true",
        help="Запустить демонстрацию в системном браузере",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Порт локального демо-сервера",
    )
    args = parser.parse_args()

    if args.browser:
        handler = partial(SimpleHTTPRequestHandler, directory=str(ASSETS))
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
        url = f"http://127.0.0.1:{args.port}/index.html"
        webbrowser.open(url)
        print(f"Демо доступно по адресу: {url}")
        print("Для остановки нажмите Ctrl+C.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
    else:
        webview.create_window(
            "АвтоРучка (Android-превью)",
            url=(ASSETS / "index.html").as_uri(),
            width=420,
            height=860,
            min_size=(360, 600),
            js_api=PreviewApi(),
            background_color="#EBEBE8",
        )
        webview.start(debug=True)
