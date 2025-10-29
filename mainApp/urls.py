from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('elements/', views.elements, name='elements'),
    path('charts/', views.charts, name='charts'),
    path('panels/', views.panels, name='panels'),
    path('notifications/', views.notifications, name='notifications'),
    path('tables/', views.tables, name='tables'),
    path('typography/', views.typography, name='typography'),
    path('icons/', views.icons, name='icons'),
]
