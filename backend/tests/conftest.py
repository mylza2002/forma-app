import os

import pytest
from django.conf import settings


@pytest.fixture(scope="session")
def django_db_setup():
    # The disposable Compose project already migrated this DB as forma_migrator.
    db = settings.DATABASES["default"]
    if (
        settings.FORMA_ENV != "test"
        or db["NAME"] != "forma_test"
        or db["USER"] != "forma_app"
        or not os.getenv("FORMA_TEST_PROJECT", "").startswith("forma-ci-")
    ):
        pytest.exit("Only run on an isolated migrated test project")
