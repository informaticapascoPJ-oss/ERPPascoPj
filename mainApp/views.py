from django.shortcuts import render

def inicio(request):
    return render(request, 'index.html', {'mensaje': 'Hola Django desde plantilla'})
