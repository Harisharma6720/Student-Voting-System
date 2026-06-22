import secrets
import string

from django.contrib.auth.models import User
from django.db import models


def generate_username(prefix):
    """Generate a short, unique-ish username like 'booth-7f3a2c'."""
    suffix = secrets.token_hex(3)
    return f"{prefix}-{suffix}"


def generate_password(length=10):
    """Generate a random, readable password (letters + digits)."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


class ElectionCommissioner(models.Model):
    """
    The Election Commissioner is the only account allowed to authenticate
    voters at any booth. The Main Administrator can (re)generate this
    account's credentials at any time.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='commissioner_profile')
    full_name = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Election Commissioner"
        verbose_name_plural = "Election Commissioners"

    def __str__(self):
        return self.full_name or self.user.username

    @classmethod
    def create_with_credentials(cls, full_name=""):
        """Create (or replace) the Election Commissioner account and return
        (commissioner, plaintext_username, plaintext_password)."""
        username = generate_username('ec')
        password = generate_password()
        user = User.objects.create_user(username=username, password=password, first_name=full_name)
        commissioner = cls.objects.create(user=user, full_name=full_name)
        return commissioner, username, password

    def regenerate_credentials(self):
        username = generate_username('ec')
        password = generate_password()
        self.user.username = username
        self.user.set_password(password)
        self.user.save()
        return username, password


class Booth(models.Model):
    """A physical/virtual voting booth/station with its own login."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='booth')
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @classmethod
    def create_with_credentials(cls, name, location=""):
        """Create a booth + its login account, returning
        (booth, plaintext_username, plaintext_password)."""
        username = generate_username('booth')
        password = generate_password()
        user = User.objects.create_user(username=username, password=password)
        booth = cls.objects.create(user=user, name=name, location=location)
        return booth, username, password

    def regenerate_credentials(self):
        username = generate_username('booth')
        password = generate_password()
        self.user.username = username
        self.user.set_password(password)
        self.user.save()
        return username, password
