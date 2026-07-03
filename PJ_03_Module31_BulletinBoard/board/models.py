from django.conf import settings
from django.db import models
from django.urls import reverse


class Advertisement(models.Model):
    TANKS = 'tanks'
    HEALERS = 'healers'
    DAMAGE_DEALERS = 'damage_dealers'
    TRADERS = 'traders'
    GUILD_MASTERS = 'guild_masters'
    QUEST_GIVERS = 'quest_givers'
    BLACKSMITHS = 'blacksmiths'
    LEATHERWORKERS = 'leatherworkers'
    POTION_MAKERS = 'potion_makers'
    SPELL_MASTERS = 'spell_masters'

    CATEGORY_CHOICES = [
        (TANKS, 'Танки'),
        (HEALERS, 'Хилы'),
        (DAMAGE_DEALERS, 'ДД'),
        (TRADERS, 'Торговцы'),
        (GUILD_MASTERS, 'Гилдмастеры'),
        (QUEST_GIVERS, 'Квестгиверы'),
        (BLACKSMITHS, 'Кузнецы'),
        (LEATHERWORKERS, 'Кожевники'),
        (POTION_MAKERS, 'Зельевары'),
        (SPELL_MASTERS, 'Мастера заклинаний'),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='advertisements',
    )
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=255)
    content = models.TextField(
        help_text='Можно использовать форматирование, изображения и встроенные видео.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'объявление'
        verbose_name_plural = 'объявления'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('board:advertisement_detail', kwargs={'pk': self.pk})


class Reply(models.Model):
    post = models.ForeignKey(
        Advertisement,
        on_delete=models.CASCADE,
        related_name='replies',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='replies',
    )
    text = models.TextField(max_length=2000)
    accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'отклик'
        verbose_name_plural = 'отклики'

    def __str__(self):
        return f'Отклик от {self.author} на «{self.post}»'


class Newsletter(models.Model):
    subject = models.CharField(max_length=255)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'новостная рассылка'
        verbose_name_plural = 'новостные рассылки'

    def __str__(self):
        return self.subject
