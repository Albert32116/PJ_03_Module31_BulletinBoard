import bleach
from django import forms

from .models import Advertisement, Reply


class AdvertisementForm(forms.ModelForm):
    class Meta:
        model = Advertisement
        fields = ['category', 'title', 'content']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'd-none', 'rows': 12}),
        }

    def clean_content(self):
        content = self.cleaned_data['content']
        allowed_tags = [
            'p', 'br', 'strong', 'b', 'em', 'i', 'u', 's',
            'h1', 'h2', 'h3', 'h4', 'blockquote',
            'ul', 'ol', 'li', 'a', 'img', 'iframe',
        ]
        allowed_attributes = {
            'a': ['href', 'title', 'target', 'rel'],
            'img': ['src', 'alt', 'title', 'width', 'height'],
            'iframe': [
                'src', 'width', 'height', 'frameborder',
                'allow', 'allowfullscreen', 'title',
            ],
        }
        cleaned = bleach.clean(
            content,
            tags=allowed_tags,
            attributes=allowed_attributes,
            protocols=['http', 'https', 'mailto'],
            strip=True,
        )
        plain_text = bleach.clean(cleaned, tags=[], strip=True).strip()
        has_media = '<img' in cleaned or '<iframe' in cleaned
        if not plain_text and not has_media:
            raise forms.ValidationError('Содержание объявления не может быть пустым.')
        return cleaned


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['text']
        widgets = {
            'text': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Напишите отклик...',
                }
            ),
        }
