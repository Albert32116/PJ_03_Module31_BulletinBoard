from django.conf import settings
from django.core.mail import send_mail
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import OneTimeCode


@receiver(post_save, sender=OneTimeCode)
def send_confirmation_code(sender, instance, created, **kwargs):
    if not created:
        return

    send_mail(
        subject='Код подтверждения регистрации',
        message=(
            f'Ваш код подтверждения: {instance.code}\n\n'
            'Код действует 15 минут.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[instance.user.email],
        fail_silently=False,
    )
