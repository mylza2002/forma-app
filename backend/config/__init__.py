import os


def configure() -> None:
    mode = os.environ["FORMA_ENV"]
    if mode not in {"development", "test", "production"}:
        raise RuntimeError("Invalid FORMA_ENV")
    os.environ["DJANGO_SETTINGS_MODULE"] = f"config.settings.{mode}"
