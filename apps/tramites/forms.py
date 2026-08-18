 
# apps/tramites/forms.py
from django import forms
from .models import PerfilInversionista

class FormularioInversionista(forms.ModelForm):
    """Formulario dinámico que se adapta según respuestas"""
    
    class Meta:
        model = PerfilInversionista
        fields = [
            'nombre', 'email', 'telefono',
            'tipo_persona', 'giro_negocio', 'sector',
            'tamano_empresa', 'etapa_negocio', 'entidad', 'municipio'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '999-999-9999'}),
            'giro_negocio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Restaurante de alimentos saludables'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Hacer campos opcionales según respuestas anteriores
        if self.instance and self.instance.respuestas_formulario:
            respuestas = self.instance.respuestas_formulario
            # Lógica para ocultar/mostrar campos según respuestas
    
    def save(self, commit=True):
        perfil = super().save(commit=False)
        
        # Guardar respuestas adicionales como JSON
        respuestas_extra = {
            'fecha_registro': timezone.now().isoformat(),
            'ip_registro': self.initial.get('ip', ''),
            'user_agent': self.initial.get('user_agent', ''),
        }
        
        if perfil.respuestas_formulario:
            perfil.respuestas_formulario.update(respuestas_extra)
        else:
            perfil.respuestas_formulario = respuestas_extra
        
        if commit:
            perfil.save()
        
        return perfil