"""Settings kept in a .env file. No passwords are stored here."""

from __future__ import annotations  # allow newer type hints

import os  # system and file-permission tools
import shutil  # copy the bundled Google client file on first run
import sys  # tells us if we run as a packaged .exe
from dataclasses import dataclass  # simple data classes
from pathlib import Path  # file paths
from typing import Optional  # type hints

from dotenv import dotenv_values, set_key  # read and write the .env file

from .errors import ConfigError  # our error types

DEFAULT_MIN_WORDS = 300  # default shortest article (words)
DEFAULT_MAX_WORDS = 400  # default longest article (words)
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"  # model name given by the reviewer (not verified yet)
DEFAULT_OPENAI_MODEL = "gpt-6-luna" # model name given by the reviewer (not verified yet)

KEY_GEMINI = "GEMINI_API_KEY"  # name used inside the .env file
KEY_OPENAI = "OPENAI_API_KEY"  #
KEY_CLOUDINARY_CLOUD_NAME = "CLOUDINARY_CLOUD_NAME"
KEY_CLOUDINARY_API_KEY = "CLOUDINARY_API_KEY"
KEY_CLOUDINARY_API_SECRET = "CLOUDINARY_API_SECRET"
KEY_AI_PROVIDER = "AI_PROVIDER"
KEY_BLOG_ID = "BLOGGER_BLOG_ID"
KEY_GEMINI_MODEL = "GEMINI_MODEL"
KEY_OPENAI_MODEL = "OPENAI_MODEL"
KEY_MIN_WORDS = "MIN_WORDS"
KEY_MAX_WORDS = "MAX_WORDS"
KEY_POST_LIMIT = "POST_LIMIT_PER_DAY"
KEY_CLIENT_SECRET = "GOOGLE_CLIENT_SECRET_FILE"
KEY_THEME = "THEME_MODE"  # system, light or dark
THEME_MODES = ("system", "light", "dark")
KEY_UPDATE_REPO = "UPDATE_REPO"  # GitHub repository to look for new versions, like owner/name
KEY_UPDATE_TOKEN = "UPDATE_TOKEN"  # only needed when the repository is private


def app_dir() -> Path:
    """Folder where TAAS keeps its files."""
    # TAAS_HOME lets you use another folder
    override = os.environ.get("TAAS_HOME")
    if override:
        folder = Path(override)
    # Windows: use the AppData folder
    elif os.name == "nt":
        folder = Path(os.environ.get("APPDATA", str(Path.home()))) / "TAAS"
    else:
        folder = Path.home() / ".taas"
    # create the folder if it is missing
    folder.mkdir(parents=True, exist_ok=True)
    return folder


# Folder next to the app: next to the .exe, or the project folder when run from source
def app_folder() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


def copy_bundled_client_secret() -> Optional[Path]:
    """Copy the bundled Google client file to the user's settings folder once."""
    if not getattr(sys, "frozen", False):
        return None
    bundle = Path(getattr(sys, "_MEIPASS", app_folder())) / "client_secret.json"
    if not bundle.is_file():
        return None
    destination = app_dir() / "client_secret.json"
    if destination.exists():
        return destination
    shutil.copyfile(bundle, destination)
    return destination


# Path of the .env file
def env_path() -> Path:
    return app_dir() / ".env"


# Path of the sign-in file
def token_path() -> Path:
    return app_dir() / "token.json"


# All user settings
@dataclass
class Settings:
    ai_provider: str = "gemini"
    gemini_api_key: str = ""  # user's own Gemini key
    gemini_model: str = DEFAULT_GEMINI_MODEL  # Gemini model to use
    openai_api_key: str = ""
    openai_model: str = DEFAULT_OPENAI_MODEL
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""
    blog_id: str = ""  # chosen Blogger blog
    min_words: int = DEFAULT_MIN_WORDS  # shortest article
    max_words: int = DEFAULT_MAX_WORDS  # longest article
    post_limit_per_day: Optional[int] = None  # optional daily limit
    client_secret_file: str = ""  # path to the Google client file
    theme_mode: str = "system"  # follow Windows, or always light / dark
    update_repo: str = ""  # GitHub repository for the update check (empty = the built-in one)
    update_token: str = ""  # read-only GitHub token for a private repository (usually empty)

    def client_secret_path(self) -> Path:
        if self.client_secret_file:  # 1. a path set in the .env file
            return Path(self.client_secret_file)
        saved = app_dir() / "client_secret.json"  # 2. the TAAS settings folder
        if saved.exists():
            return saved
        beside = app_folder() / "client_secret.json"  # 3. next to the app (ships with the .exe)
        if beside.exists():
            return beside
        if getattr(sys, "frozen", False):
            bundled = Path(getattr(sys, "_MEIPASS", app_folder())) / "client_secret.json"
            if bundled.exists():
                return bundled
        return saved  # if none exists, help messages show #2


# Read a whole number from the settings
def _int(values: dict, key: str, default: Optional[int]) -> Optional[int]:
    # empty value = use the default
    raw = (values.get(key) or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ConfigError(f"Setting {key} must be a whole number, not '{raw}'.")


def load_settings(path: Optional[Path] = None) -> Settings:
    """Read settings. No file means default values."""
    path = Path(path) if path else env_path()
    # read the file without changing system settings
    values = dotenv_values(path) if path.exists() else {}

    settings = Settings(
        ai_provider=(values.get(KEY_AI_PROVIDER) or "gemini").strip().lower() or "gemini",
        gemini_api_key=(values.get(KEY_GEMINI) or "").strip(),
        gemini_model=(values.get(KEY_GEMINI_MODEL) or "").strip() or DEFAULT_GEMINI_MODEL,
        openai_api_key=(values.get(KEY_OPENAI) or "").strip(),
        openai_model=(values.get(KEY_OPENAI_MODEL) or "").strip() or DEFAULT_OPENAI_MODEL,
        cloudinary_cloud_name=(values.get(KEY_CLOUDINARY_CLOUD_NAME) or "").strip(),
        cloudinary_api_key=(values.get(KEY_CLOUDINARY_API_KEY) or "").strip(),
        cloudinary_api_secret=(values.get(KEY_CLOUDINARY_API_SECRET) or "").strip(),
        blog_id=(values.get(KEY_BLOG_ID) or "").strip(),
        min_words=_int(values, KEY_MIN_WORDS, DEFAULT_MIN_WORDS),
        max_words=_int(values, KEY_MAX_WORDS, DEFAULT_MAX_WORDS),
        post_limit_per_day=_int(values, KEY_POST_LIMIT, None),
        client_secret_file=(values.get(KEY_CLIENT_SECRET) or "").strip(),
        theme_mode=_theme_mode(values.get(KEY_THEME)),
        update_repo=(values.get(KEY_UPDATE_REPO) or "").strip(),
        update_token=(values.get(KEY_UPDATE_TOKEN) or "").strip(),
    )
    validate_settings(settings)
    return settings


# Check the settings make sense
def validate_settings(settings: Settings) -> None:
    if settings.ai_provider not in ("gemini", "openai"):
        raise ConfigError("AI provider must be Gemini or OpenAI.")
    if settings.min_words < 1:
        raise ConfigError("Minimum word count must be at least 1.")
    if settings.min_words > settings.max_words:
        raise ConfigError(
            "Minimum word count cannot be larger than the maximum word count."
        )
    if settings.post_limit_per_day is not None and settings.post_limit_per_day < 1:
        raise ConfigError("The posting limit must be at least 1 per day.")


def save_setting(key: str, value: str, path: Optional[Path] = None) -> None:
    """Save one setting. Other lines stay."""
    path = Path(path) if path else env_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("", encoding="utf-8")
    # quote_mode never = no quotes around values
    set_key(str(path), key, str(value), quote_mode="never")


# Make sure the theme setting is one we know
def _theme_mode(value):
    value = (value or "").strip().lower()
    return value if value in THEME_MODES else "system"


# Save all settings
def save_settings(settings: Settings, path: Optional[Path] = None) -> None:
    validate_settings(settings)
    save_setting(KEY_AI_PROVIDER, settings.ai_provider, path)
    save_setting(KEY_GEMINI, settings.gemini_api_key, path)
    save_setting(KEY_GEMINI_MODEL, settings.gemini_model, path)
    save_setting(KEY_OPENAI, settings.openai_api_key, path)
    save_setting(KEY_OPENAI_MODEL, settings.openai_model, path)
    save_setting(KEY_CLOUDINARY_CLOUD_NAME, settings.cloudinary_cloud_name, path)
    save_setting(KEY_CLOUDINARY_API_KEY, settings.cloudinary_api_key, path)
    save_setting(KEY_CLOUDINARY_API_SECRET, settings.cloudinary_api_secret, path)
    save_setting(KEY_BLOG_ID, settings.blog_id, path)
    save_setting(KEY_MIN_WORDS, str(settings.min_words), path)
    save_setting(KEY_MAX_WORDS, str(settings.max_words), path)
    save_setting(
        KEY_POST_LIMIT,
        "" if settings.post_limit_per_day is None else str(settings.post_limit_per_day),
        path,
    )
    save_setting(KEY_CLIENT_SECRET, settings.client_secret_file, path)
