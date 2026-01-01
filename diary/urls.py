from django.urls import path
from . import views

urlpatterns = [
    path('', views.diary_list, name='diary_list'),
    path('entry/<int:pk>/', views.diary_detail, name='diary_detail'),
    path('entry/new/', views.diary_create, name='diary_create'),
    path('entry/<int:pk>/edit/', views.diary_update, name='diary_update'),
    path('entry/<int:pk>/delete/', views.diary_delete, name='diary_delete'),
    path('calendar/', views.diary_calendar, name='diary_calendar'),
    path('entries/<int:year>/<int:month>/<int:day>/', views.diary_entries_by_date, name='diary_entries_by_date'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
]
