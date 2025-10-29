from django.shortcuts import render

def index(request):
    return render(request, 'main/index.html', {'mensaje': 'Hola Django desde plantilla'})

def elements(request):
    return render(request, 'main/elements.html')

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