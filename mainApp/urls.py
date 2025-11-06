from django.urls import path
from . import views

urlpatterns = [
    # ------ Paginas de Inicio ------
    path('', views.index, name='index'),
    # ------- Fin Inicio -------

    # ------ Paginas de Reportes ------
    path('produccion/', views.produccion, name='produccion'),
     path('resoluciones/', views.resoluciones, name='resoluciones'),
    path('notificacion/', views.notificacion, name='notificacion'),
    path('audiencias/', views.audiencias, name='audiencias'),
    path('ingresos/', views.ingresos, name='ingresos'),
    # ------- Fin Reportes -------
    
    # ------ Paginas de Visitas ------
    path('visitas/', views.visitas, name='visitas'),
    # ------- Fin Visitas -------

    path('charts/', views.charts, name='charts'),
    path('panels/', views.panels, name='panels'),
    path('notifications/', views.notifications, name='notifications'),
    path('tables/', views.tables, name='tables'),
    path('typography/', views.typography, name='typography'),
    path('icons/', views.icons, name='icons'),
]
