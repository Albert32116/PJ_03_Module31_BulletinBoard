from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import OneTimeCode

User = get_user_model()


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class RegistrationTests(TestCase):
    def test_registration_creates_inactive_user_and_sends_code(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'email': 'player@example.com',
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
        )
        self.assertRedirects(response, reverse('accounts:confirm_email'))
        user = User.objects.get(username='player@example.com')
        self.assertFalse(user.is_active)
        self.assertTrue(OneTimeCode.objects.filter(user=user).exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['player@example.com'])

    def test_correct_code_activates_user(self):
        user = User.objects.create_user(
            username='player@example.com',
            email='player@example.com',
            password='StrongPass123!',
            is_active=False,
        )
        confirmation = OneTimeCode.objects.create(user=user, code='123456')
        mail.outbox.clear()

        response = self.client.post(
            reverse('accounts:confirm_email'),
            {'email': user.email, 'code': confirmation.code},
        )
        self.assertRedirects(response, reverse('board:advertisement_list'))
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertFalse(OneTimeCode.objects.filter(user=user).exists())
