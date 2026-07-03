from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import AdvertisementForm, ReplyForm
from .models import Advertisement, Reply


class AdvertisementListView(ListView):
    model = Advertisement
    template_name = 'board/advertisement_list.html'
    context_object_name = 'advertisements'
    paginate_by = 10

    def get_queryset(self) -> QuerySet:
        queryset = Advertisement.objects.select_related('author')
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Advertisement.CATEGORY_CHOICES
        context['selected_category'] = self.request.GET.get('category', '')
        return context


class AdvertisementDetailView(DetailView):
    model = Advertisement
    template_name = 'board/advertisement_detail.html'
    context_object_name = 'advertisement'

    def get_queryset(self):
        return Advertisement.objects.select_related('author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reply_form'] = ReplyForm()
        return context


class AdvertisementCreateView(LoginRequiredMixin, CreateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'board/advertisement_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Объявление создано.')
        return super().form_valid(form)


class AdvertisementOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.error(self.request, 'Изменять объявление может только его автор.')
        return redirect('board:advertisement_list')


class AdvertisementUpdateView(AdvertisementOwnerMixin, UpdateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'board/advertisement_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Объявление обновлено.')
        return super().form_valid(form)


class AdvertisementDeleteView(AdvertisementOwnerMixin, DeleteView):
    model = Advertisement
    template_name = 'board/advertisement_confirm_delete.html'
    success_url = reverse_lazy('board:advertisement_list')

    def form_valid(self, form):
        messages.success(self.request, 'Объявление удалено.')
        return super().form_valid(form)


@require_POST
def create_reply(request: HttpRequest, pk: int) -> HttpResponse:
    if not request.user.is_authenticated:
        return redirect(f'{reverse_lazy("accounts:login")}?next={request.path}')

    advertisement = get_object_or_404(
        Advertisement.objects.select_related('author'),
        pk=pk,
    )
    if advertisement.author == request.user:
        messages.error(request, 'Нельзя оставлять отклик на собственное объявление.')
        return redirect(advertisement)

    form = ReplyForm(request.POST)
    if form.is_valid():
        reply = form.save(commit=False)
        reply.post = advertisement
        reply.author = request.user
        reply.save()
        messages.success(request, 'Отклик отправлен автору объявления.')
    else:
        messages.error(request, 'Не удалось отправить отклик. Проверьте текст.')
    return redirect(advertisement)


class MyRepliesView(LoginRequiredMixin, ListView):
    model = Reply
    template_name = 'board/my_replies.html'
    context_object_name = 'replies'
    paginate_by = 20

    def get_queryset(self):
        queryset = (
            Reply.objects.filter(post__author=self.request.user)
            .select_related('post', 'author', 'post__author')
        )
        post_id = self.request.GET.get('post')
        if post_id and self.request.user.advertisements.filter(pk=post_id).exists():
            queryset = queryset.filter(post_id=post_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['my_posts'] = self.request.user.advertisements.only('id', 'title')
        context['selected_post'] = self.request.GET.get('post', '')
        return context


@require_POST
def accept_reply(request: HttpRequest, pk: int) -> HttpResponse:
    if not request.user.is_authenticated:
        return redirect('accounts:login')

    reply = get_object_or_404(
        Reply.objects.select_related('post', 'author'),
        pk=pk,
        post__author=request.user,
    )
    if not reply.accepted:
        reply.accepted = True
        reply.save(update_fields=['accepted'])
        messages.success(request, 'Отклик принят. Автору отправлено уведомление.')
    return redirect('board:my_replies')


@require_POST
def delete_reply(request: HttpRequest, pk: int) -> HttpResponse:
    if not request.user.is_authenticated:
        return redirect('accounts:login')

    reply = get_object_or_404(
        Reply,
        pk=pk,
        post__author=request.user,
    )
    reply.delete()
    messages.success(request, 'Отклик удалён.')
    return redirect('board:my_replies')


class AboutView(TemplateView):
    template_name = 'static_pages/about.html'


class RulesView(TemplateView):
    template_name = 'static_pages/rules.html'
