import secrets

from .models import OneTimeCode


def generate_confirmation_code():
    while True:
        code = f'{secrets.randbelow(1_000_000):06d}'
        if not OneTimeCode.objects.filter(code=code).exists():
            return code
