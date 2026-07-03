from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail, send_mass_mail
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Newsletter, Reply

User = get_user_model()


@receiver(post_save, sender=Reply)
def send_new_reply_notification(sender, instance, created, **kwargs):
    if not created or instance.author_id == instance.post.author_id:
        return

    send_mail(
        subject=f'Новый отклик на объявление «{instance.post.title}»',
        message=(
            f'Пользователь {instance.author.email} оставил отклик:\n\n'
            f'{instance.text}\n\n'
            'Отклик можно принять или удалить в личном разделе сайта.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[instance.post.author.email],
        fail_silently=False,
    )


@receiver(pre_save, sender=Reply)
def mark_reply_acceptance(sender, instance, **kwargs):
    instance._became_accepted = False
    if not instance.pk or not instance.accepted:
        return

    old_value = (
        sender.objects.filter(pk=instance.pk)
        .values_list('accepted', flat=True)
        .first()
    )
    instance._became_accepted = old_value is False


@receiver(post_save, sender=Reply)
def send_reply_accepted_notification(sender, instance, created, **kwargs):
    if created or not getattr(instance, '_became_accepted', False):
        return

    send_mail(
        subject=f'Ваш отклик на «{instance.post.title}» принят',
        message=(
            f'Автор объявления «{instance.post.title}» принял ваш отклик.\n\n'
            f'Текст отклика: {instance.text}'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[instance.author.email],
        fail_silently=False,
    )


@receiver(post_save, sender=Newsletter)
def send_newsletter(sender, instance, created, **kwargs):
    if not created:
        return

    emails = list(
        User.objects.filter(is_active=True)
        .exclude(email='')
        .values_list('email', flat=True)
    )
    messages = [
        (
            instance.subject,
            instance.body,
            settings.DEFAULT_FROM_EMAIL,
            [email],
        )
        for email in emails
    ]
    if messages:
        send_mass_mail(messages, fail_silently=False)
