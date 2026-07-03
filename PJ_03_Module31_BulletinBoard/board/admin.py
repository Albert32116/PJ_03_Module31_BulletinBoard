from django.contrib import admin

from .models import Advertisement, Newsletter, Reply


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at', 'updated_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'content', 'author__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ('post', 'author', 'accepted', 'created_at')
    list_filter = ('accepted', 'created_at')
    search_fields = ('text', 'post__title', 'author__email')
    readonly_fields = ('created_at',)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_at')
    search_fields = ('subject', 'body')
    readonly_fields = ('created_at',)

    fieldsets = (
        (None, {
            'fields': ('subject', 'body'),
            'description': 'После сохранения новая рассылка будет отправлена всем активным пользователям.',
        }),
        ('Служебная информация', {'fields': ('created_at',)}),
    )
