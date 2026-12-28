import uuid

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import validate_email
from django.db import models
from django.db.models.functions import Lower, Trim


class Role(models.TextChoices):
    SUPERADMIN = "SUPERADMIN"
    TRAINER = "TRAINER"
    CLIENT = "CLIENT"


class UserManager(BaseUserManager):
    @classmethod
    def normalize_email(cls, email):
        return (email or "").strip().lower()

    def create_user(self, email, role, password=None, **extra):
        email = self.normalize_email(email)
        validate_email(email)
        user = self.model(email=email, role=Role(role), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, role=Role.SUPERADMIN, **extra):
        if not password:
            raise ValueError("Password required")
        for flag in ("is_staff", "is_superuser", "is_active"):
            if extra.setdefault(flag, True) is not True:
                raise ValueError(flag)
        return self.create_user(email, role, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["role"]

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="account_email_ci"),
            models.CheckConstraint(
                condition=models.Q(role__in=Role.values), name="account_role_valid"
            ),
            models.CheckConstraint(
                condition=~models.Q(email="") & models.Q(email=Trim("email")),
                name="account_email_trimmed",
            ),
        ]

    def clean_fields(self, exclude=None):
        self.email = UserManager.normalize_email(self.email)
        super().clean_fields(exclude=exclude)

    def save(self, *args, **kwargs):
        self.email = UserManager.normalize_email(self.email)
        super().save(*args, **kwargs)
