from django import forms
from .models import Cita
import datetime

class CitaForm(forms.ModelForm):
    """Formulario para agendar una cita"""
    
    class Meta:
        model = Cita
        fields = [
            'nombre', 'email', 'telefono',
            'fecha', 'hora',
            'empresa', 'descripcion'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'Tu nombre completo'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'tu@correo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': '55 1234 5678'
            }),
            'fecha': forms.DateInput(attrs={
                'type': 'hidden',
            }),
            'hora': forms.TimeInput(attrs={
                'type': 'hidden',
            }),
            'empresa': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'Nombre de tu empresa o proyecto'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'rows': 4,
                'placeholder': 'Describe brevemente el motivo de tu cita...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop('servicio', None)
        self.fields.pop('municipio', None)
    
    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha:
            hoy = datetime.date.today()
            if fecha < hoy:
                raise forms.ValidationError('La fecha no puede ser en el pasado')
            if fecha.weekday() > 4:
                raise forms.ValidationError('Las citas solo están disponibles de lunes a viernes')
        return fecha
    
    def clean_hora(self):
        hora = self.cleaned_data.get('hora')
        if hora:
            hora_min = datetime.time(9, 0)
            hora_max = datetime.time(15, 0)
            if hora < hora_min or hora > hora_max:
                raise forms.ValidationError('Las citas solo están disponibles de 9:00 AM a 3:00 PM')
            if hora.minute not in [0, 30]:
                raise forms.ValidationError('Las citas se agendan cada 30 minutos')
        return hora