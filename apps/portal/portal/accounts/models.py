from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """The portal's user model.

    Empty for now. It exists so fields (such as an AD object id or a default line) can be
    added later with an ordinary migration instead of a painful user-model swap.
    """
