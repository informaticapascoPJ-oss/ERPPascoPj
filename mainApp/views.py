from django.shortcuts import render
from .models import Oficina

# ------ Paginas de Inicio ------
def index(request):
    return render(request, 'main/index.html', {'mensaje': 'Hola Django desde plantilla'})
# ------- Fin Inicio -------

# ------ Paginas de Reportes ------
def produccion(request):
    return render(request, 'main/Reportes/produccion.html')

def resoluciones(request):
    return render(request, 'main/Reportes/resoluciones.html')

def notificacion(request):
    return render(request, 'main/Reportes/notificaciones.html')

def audiencias(request):
    return render(request, 'main/Reportes/audiencias.html')

def ingresos(request):
    return render(request, 'main/Reportes/ingresos.html')
# ------- Fin Reportes -------

# ------ Paginas de Visitas ------
def visitas(request):
    oficinas = Oficina.objects.all()
    #  {'oficinas': oficinas} -> Para exportar los datos de la tabla oficina.
    return render(request, 'main/visitas.html', {'oficinas': oficinas})
# ------ Fin Visitas -------

def charts(request):
    return render(request, 'main/charts.html')

def panels(request):
    return render(request, 'mainApp/panels.html')

def notifications(request):
    return render(request, 'mainApp/notifications.html')

def tables(request):
    return render(request, 'mainApp/tables.html')

def typography(request):
    return render(request, 'mainApp/typography.html')

def icons(request):
    return render(request, 'mainApp/icons.html')