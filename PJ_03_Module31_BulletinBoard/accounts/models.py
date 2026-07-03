from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class OneTimeCode(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='one_time_code',
    )
    code = models.CharField(max_length=6, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'одноразовый код'
        verbose_name_plural = 'одноразовые коды'

    def __str__(self):
        return f'{self.user.email}: {self.code}'

    def is_expired(self):
        return self.created_at < timezone.now() - timedelta(minutes=15)
