# mainApp/forms.py

from django import forms
from .models import t_Usuario, t_Visita

class UsuarioForm(forms.ModelForm):
    """Formulario para registrar un nuevo t_Usuario."""
    class Meta:
        model = t_Usuario
        # Usamos los nombres de campo de tu modelo
        fields = ['f_dni', 'f_nombre', 'f_apellido_paterno', 'f_apellido_materno']
        
        # Estilizado para Bootstrap
        widgets = {
            'f_dni': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI / Documento'}),
            'f_nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre(s)'}),
            'f_apellido_paterno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido Paterno'}),
            'f_apellido_materno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido Materno'}),
        }