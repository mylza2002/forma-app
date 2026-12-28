import uuid

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, ProgrammingError, connection, transaction

from apps.accounts.models import Role, User

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("role", Role.values)
def test_product_roles(role):
    user = User.objects.create_user("  Test@Example.invalid ", role)
    user.refresh_from_db()
    assert isinstance(user.pk, uuid.UUID)
    assert user.email == "test@example.invalid"
    assert not user.is_staff and not user.is_superuser and user.is_active
    assert not user.has_usable_password()
    assert user.created_at <= user.updated_at
    user.email = "   NEW@EXAMPLE.invalid"
    user.full_clean()
    assert user.email == "new@example.invalid"
    user.save()
    assert User.objects.get(email=user.email).pk == user.pk
    user.delete()
    assert not User.objects.exists()


def test_internal_admin_is_explicit():
    email = "internal@example.invalid"
    password = uuid.uuid4().hex
    user = User.objects.create_superuser(email, password)
    assert user.is_superuser and user.is_staff
    assert user.password.startswith("argon2$") and user.check_password(password)
    with pytest.raises(ValueError):
        User.objects.create_superuser(email, None)
    with pytest.raises(ValueError):
        User.objects.create_superuser(email, password, is_staff=False)
    with pytest.raises(ValidationError):
        User.objects.create_user("invalid", Role.CLIENT)


@pytest.mark.parametrize(
    "change",
    [
        {"email": "A@EXAMPLE.INVALID"},
        {"role": "OTHER"},
        {"email": ""},
        {"email": " a@example.invalid "},
    ],
)
def test_database_constraints(change):
    User.objects.create_user("a@example.invalid", Role.CLIENT)
    other = User.objects.create_user("other@example.invalid", Role.TRAINER)
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=other.pk).update(**change)


def test_permissions():
    with connection.cursor() as c:
        c.execute(
            "SELECT current_user, current_database(), current_setting('TimeZone'), similarity('abc','abc')"
        )
        assert c.fetchone() == ("forma_app", "forma_test", "UTC", 1)
        c.execute(
            "SELECT rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        )
        assert not any(c.fetchone())
        c.execute(
            "SELECT has_sequence_privilege(current_user, 'django_content_type_id_seq', 'USAGE')"
        )
        assert c.fetchone()[0]
        for sql in (
            "DELETE FROM django_migrations WHERE false",
            "CREATE TABLE forma.forbidden(id int)",
            "CREATE TABLE public.forbidden(id int)",
            "SET ROLE forma_migrator",
            "ALTER TABLE accounts_user ADD COLUMN forbidden int",
            "CREATE TEMP TABLE forbidden(id int)",
        ):
            with pytest.raises(ProgrammingError), transaction.atomic():
                c.execute(sql)
