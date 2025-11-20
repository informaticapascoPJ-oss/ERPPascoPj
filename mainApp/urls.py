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
    path('visitas/', views.visitas, name='visitas_url'),
    # ------- Fin Visitas -------

    # NUEVA URL para buscar el DNI vía AJAX
    path('api/buscar_usuario/', views.buscar_usuario_por_dni, name='buscar_usuario_dni_url'),

    # Registro de Usuario (Página Separada)
    path('usuario/registro/', views.mostrar_registro_usuario, name='mostrar_registro_usuario_url'),
    path('usuario/registrar/', views.registrar_usuario, name='registrar_usuario_url'),
    
    # Registro de Visita (Lógica principal en la página 'visitas')
    path('visitas/registrar_entrada/', views.registrar_visita, name='registrar_visita_url'),
    path('visitas/registrar_salida/<int:visita_id>/', views.registrar_salida, name='registrar_salida_url'),

    path('charts/', views.charts, name='charts'),
    path('panels/', views.panels, name='panels'),
    path('notifications/', views.notifications, name='notifications'),
    path('tables/', views.tables, name='tables'),
    path('typography/', views.typography, name='typography'),
    path('icons/', views.icons, name='icons'),
]
