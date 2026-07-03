from django.urls import path

from . import views

app_name = 'board'

urlpatterns = [
    path('', views.AdvertisementListView.as_view(), name='advertisement_list'),
    path('advertisements/create/', views.AdvertisementCreateView.as_view(), name='advertisement_create'),
    path('advertisements/<int:pk>/', views.AdvertisementDetailView.as_view(), name='advertisement_detail'),
    path('advertisements/<int:pk>/edit/', views.AdvertisementUpdateView.as_view(), name='advertisement_update'),
    path('advertisements/<int:pk>/delete/', views.AdvertisementDeleteView.as_view(), name='advertisement_delete'),
    path('advertisements/<int:pk>/reply/', views.create_reply, name='reply_create'),
    path('my-replies/', views.MyRepliesView.as_view(), name='my_replies'),
    path('replies/<int:pk>/accept/', views.accept_reply, name='reply_accept'),
    path('replies/<int:pk>/delete/', views.delete_reply, name='reply_delete'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('rules/', views.RulesView.as_view(), name='rules'),
]
