from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Creates users identified by email instead of username."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra_fields)

    def get_by_natural_key(self, email):
        # Case-insensitive login: "Alice@Example.com" finds "alice@example.com".
        return self.get(email__iexact=email)


class User(AbstractUser):
    """Our user model. Same as Django's standard user, but logs in with email."""

    username = None
    email = models.EmailField("email address", unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email


class FailedLogin(models.Model):
    """One wrong-password attempt at the log in page (issue #120).

    Stored in the database (not Django's cache) so every web server process on Render sees the same count.
    accounts/login_limit.py counts the rows from the last 15 minutes; old rows are tidied up automatically.
    """

    email = models.CharField(max_length=254, blank=True, db_index=True)  # lower-cased, as typed (may not exist)
    ip = models.GenericIPAddressField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "failed login"

    def __str__(self):
        return f"{self.email or '(no email)'} from {self.ip or 'unknown address'} at {self.created_at:%Y-%m-%d %H:%M}"
