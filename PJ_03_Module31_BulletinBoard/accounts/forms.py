from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class RegistrationForm(forms.Form):
    email = forms.EmailField(label='E-mail', max_length=150)
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Повторите пароль', widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким e-mail уже существует.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Пароли не совпадают.')
        if password1:
            validate_password(password1)
        return cleaned_data

    def save(self):
        email = self.cleaned_data['email']
        return User.objects.create_user(
            username=email,
            email=email,
            password=self.cleaned_data['password1'],
            is_active=False,
        )


class ConfirmationCodeForm(forms.Form):
    email = forms.EmailField(label='E-mail')
    code = forms.CharField(label='Код подтверждения', max_length=6, min_length=6)


class EmailLoginForm(forms.Form):
    email = forms.EmailField(label='E-mail')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)
