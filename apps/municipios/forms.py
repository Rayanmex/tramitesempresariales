from django import forms
from .models import Municipio

class MunicipioForm(forms.ModelForm):
    class Meta:
        model = Municipio
        fields = '__all__'
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del municipio'}),
            'cabecera_municipal': forms.TextInput(attrs={'class': 'form-control'}),
            'imagen': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            # Puedes agregar más widgets según necesites
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hacer que algunos campos sean opcionales si es necesario
        self.fields['imagen'].required = False