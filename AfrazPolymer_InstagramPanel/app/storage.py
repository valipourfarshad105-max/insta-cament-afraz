import base64
import json
import os
from pathlib import Path
from typing import Any, Dict


DEFAULT_CONFIG: Dict[str, Any] = {
    "username": "",
    "password_enc": "",
    "search_text": "",
    "comment_text": "",
    "interval_seconds": 60,
    "start_delay_seconds": 0,
    "max_comments": 20,
    "headless": False,
}


def get_app_dir() -> Path:
    # Store config next to the app so it's portable.
    base = Path(os.environ.get("APPDATA") or Path.home())
    app_dir = base / "InstagramDashboard"
    try:
        app_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        # Fallback to local folder
        app_dir = Path(__file__).resolve().parent.parent / "data"
        app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_config_path() -> Path:
    return get_app_dir() / "config.json"


def get_report_path() -> Path:
    return get_app_dir() / "report.csv"


def _encode_password(password: str) -> str:
    if not password:
        return ""
    # Simple obfuscation (NOT strong security). Keeps password out of plain sight.
    raw = password.encode("utf-8")
    return base64.b64encode(raw[::-1]).decode("ascii")


def _decode_password(token: str) -> str:
    if not token:
        return ""
    try:
        raw = base64.b64decode(token.encode("ascii"))
        return raw[::-1].decode("utf-8")
    except Exception:
        return ""


def load_config() -> Dict[str, Any]:
    path = get_config_path()
    cfg = dict(DEFAULT_CONFIG)
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                cfg.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
        except Exception:
            pass
    # decode password for in-memory use
    cfg["password"] = _decode_password(cfg.get("password_enc", ""))
    return cfg


def save_config(cfg: Dict[str, Any]) -> Path:
    path = get_config_path()
    data = dict(DEFAULT_CONFIG)
    for k in DEFAULT_CONFIG.keys():
        if k in cfg:
            data[k] = cfg[k]
    # encode password
    password = cfg.get("password", "")
    data["password_enc"] = _encode_password(password)
    # never write plain password
    if "password" in data:
        del data["password"]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
