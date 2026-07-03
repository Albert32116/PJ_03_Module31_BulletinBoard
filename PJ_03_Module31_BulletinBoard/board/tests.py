from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Advertisement, Reply

User = get_user_model()


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class BoardTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner@example.com',
            email='owner@example.com',
            password='StrongPass123!',
        )
        self.other = User.objects.create_user(
            username='other@example.com',
            email='other@example.com',
            password='StrongPass123!',
        )
        self.post = Advertisement.objects.create(
            author=self.owner,
            category=Advertisement.TANKS,
            title='Нужен танк',
            content='<p>Ищем игрока</p>',
        )

    def test_only_author_can_edit_advertisement(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse('board:advertisement_update', args=[self.post.pk]))
        self.assertRedirects(response, reverse('board:advertisement_list'))

    def test_reply_sends_email_to_post_author(self):
        self.client.force_login(self.other)
        response = self.client.post(
            reverse('board:reply_create', args=[self.post.pk]),
            {'text': 'Готов присоединиться'},
        )
        self.assertRedirects(response, self.post.get_absolute_url())
        self.assertEqual(Reply.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['owner@example.com'])

    def test_acceptance_sends_email_to_reply_author(self):
        reply = Reply.objects.create(
            post=self.post,
            author=self.other,
            text='Готов присоединиться',
        )
        mail.outbox.clear()
        self.client.force_login(self.owner)
        response = self.client.post(reverse('board:reply_accept', args=[reply.pk]))
        self.assertRedirects(response, reverse('board:my_replies'))
        reply.refresh_from_db()
        self.assertTrue(reply.accepted)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['other@example.com'])

    def test_private_replies_page_contains_only_owner_replies(self):
        another_owner = User.objects.create_user(
            username='another@example.com',
            email='another@example.com',
            password='StrongPass123!',
        )
        another_post = Advertisement.objects.create(
            author=another_owner,
            category=Advertisement.HEALERS,
            title='Нужен хил',
            content='<p>Описание</p>',
        )
        Reply.objects.create(post=self.post, author=self.other, text='Для владельца')
        Reply.objects.create(post=another_post, author=self.other, text='Для другого')
        mail.outbox.clear()

        self.client.force_login(self.owner)
        response = self.client.get(reverse('board:my_replies'))
        self.assertContains(response, 'Для владельца')
        self.assertNotContains(response, 'Для другого')

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AdditionalBoardTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner2@example.com',
            email='owner2@example.com',
            password='StrongPass123!',
        )
        self.other = User.objects.create_user(
            username='other2@example.com',
            email='other2@example.com',
            password='StrongPass123!',
        )
        self.post = Advertisement.objects.create(
            author=self.owner,
            category=Advertisement.TRADERS,
            title='Торговое объявление',
            content='<p>Описание</p>',
        )

    def test_author_cannot_reply_to_own_post(self):
        self.client.force_login(self.owner)
        self.client.post(
            reverse('board:reply_create', args=[self.post.pk]),
            {'text': 'Собственный отклик'},
        )
        self.assertFalse(Reply.objects.exists())

    def test_non_owner_cannot_accept_reply(self):
        reply = Reply.objects.create(post=self.post, author=self.other, text='Отклик')
        mail.outbox.clear()
        third = User.objects.create_user(
            username='third@example.com',
            email='third@example.com',
            password='StrongPass123!',
        )
        self.client.force_login(third)
        response = self.client.post(reverse('board:reply_accept', args=[reply.pk]))
        self.assertEqual(response.status_code, 404)
        reply.refresh_from_db()
        self.assertFalse(reply.accepted)
        self.assertEqual(len(mail.outbox), 0)

    def test_newsletter_is_sent_to_active_users(self):
        from .models import Newsletter

        mail.outbox.clear()
        Newsletter.objects.create(subject='Новости сервера', body='Текст рассылки')
        recipients = sorted(message.to[0] for message in mail.outbox)
        self.assertEqual(recipients, ['other2@example.com', 'owner2@example.com'])
