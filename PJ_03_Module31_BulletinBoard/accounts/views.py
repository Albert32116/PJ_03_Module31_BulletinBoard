from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ConfirmationCodeForm, EmailLoginForm, RegistrationForm
from .models import OneTimeCode
from .utils import generate_confirmation_code

User = get_user_model()


def register_view(request):
    if request.user.is_authenticated:
        return redirect('board:advertisement_list')

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = form.save()
            OneTimeCode.objects.create(
                user=user,
                code=generate_confirmation_code(),
            )
        request.session['confirmation_email'] = user.email
        messages.success(request, 'Код подтверждения отправлен на указанный e-mail.')
        return redirect('accounts:confirm_email')

    return render(request, 'accounts/register.html', {'form': form})


def confirm_email_view(request):
    initial = {'email': request.session.get('confirmation_email', '')}
    form = ConfirmationCodeForm(request.POST or None, initial=initial)

    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email'].strip().lower()
        code = form.cleaned_data['code']

        confirmation = (
            OneTimeCode.objects.select_related('user')
            .filter(user__username__iexact=email, code=code)
            .first()
        )

        if confirmation is None:
            form.add_error('code', 'Неверный код подтверждения.')
        elif confirmation.is_expired():
            confirmation.delete()
            form.add_error('code', 'Срок действия кода истёк. Запросите новый код.')
        else:
            user = confirmation.user
            user.is_active = True
            user.save(update_fields=['is_active'])
            confirmation.delete()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            request.session.pop('confirmation_email', None)
            messages.success(request, 'Регистрация подтверждена. Добро пожаловать!')
            return redirect('board:advertisement_list')

    return render(request, 'accounts/confirm_email.html', {'form': form})


@require_POST
def resend_code_view(request):
    email = request.POST.get('email', '').strip().lower()
    user = User.objects.filter(username__iexact=email, is_active=False).first()

    if user is None:
        messages.error(request, 'Неактивный пользователь с таким e-mail не найден.')
        return redirect('accounts:confirm_email')

    OneTimeCode.objects.filter(user=user).delete()
    OneTimeCode.objects.create(user=user, code=generate_confirmation_code())
    request.session['confirmation_email'] = user.email
    messages.success(request, 'Новый код отправлен на e-mail.')
    return redirect('accounts:confirm_email')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('board:advertisement_list')

    form = EmailLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email'].strip().lower()
        password = form.cleaned_data['password']
        user = authenticate(request, username=email, password=password)

        if user is None:
            form.add_error(None, 'Неверный e-mail или пароль либо регистрация не подтверждена.')
        else:
            login(request, user)
            messages.success(request, 'Вы вошли в систему.')
            next_url = request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('board:advertisement_list')

    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы.')
    return redirect('board:advertisement_list')
