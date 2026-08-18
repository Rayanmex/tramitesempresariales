from django import forms
from apps.tramites.models import PerfilInversionista

class PerfilEmpresarialForm(forms.ModelForm):
    """
    Formulario para que los empresarios registren su perfil
    y obtengan recomendaciones de trámites
    """
    
    class Meta:
        model = PerfilInversionista
        fields = [
            'nombre',
            'email', 
            'telefono',
            'tipo_persona',
            'giro_negocio',
            'sector',
            'tamano_empresa',
            'etapa_negocio',
            'entidad',
            'municipio',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
                'placeholder': 'Nombre completo'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
                'placeholder': 'correo@ejemplo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
                'placeholder': '99 9999 9999'
            }),
            'giro_negocio': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
                'placeholder': 'Ej: Restaurante, Tienda de ropa, etc.'
            }),
            'entidad': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
            }),
            'municipio': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
                'placeholder': 'Ej: Centro, Cárdenas, etc.'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Opciones para los selects
        self.fields['tipo_persona'].widget = forms.Select(
            attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
            },
            choices=[('', 'Selecciona tipo de persona'), ('fisica', 'Persona Física'), ('moral', 'Persona Moral')]
        )
        self.fields['sector'].widget = forms.Select(
            attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
            },
            choices=[('', 'Selecciona sector'), 
                    ('industrial', 'Industrial'), ('comercial', 'Comercial'), 
                    ('servicios', 'Servicios'), ('agropecuario', 'Agropecuario'),
                    ('turismo', 'Turismo'), ('tecnologia', 'Tecnología'),
                    ('construccion', 'Construcción'), ('energia', 'Energía')]
        )
        self.fields['tamano_empresa'].widget = forms.Select(
            attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
            },
            choices=[('', 'Tamaño de empresa'),
                    ('micro', 'Microempresa (1-5 empleados)'),
                    ('pequena', 'Pequeña empresa (6-30 empleados)'),
                    ('mediana', 'Mediana empresa (31-100 empleados)'),
                    ('grande', 'Gran empresa (más de 100 empleados)')]
        )
        self.fields['etapa_negocio'].widget = forms.Select(
            attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
            },
            choices=[('', 'Etapa del negocio'),
                    ('idea', 'Solo tengo una idea / Planeación'),
                    ('constitucion', 'Necesito constituir mi empresa'),
                    ('operacion', 'Ya estoy en operación'),
                    ('expansion', 'Quiero expandir mi negocio')]
        )
        # Estado por defecto
        self.fields['entidad'].initial = 'Tabasco'


class TramiteRecomendacionForm(forms.Form):
    """
    Formulario para recomendaciones avanzadas de trámites
    """
    TIPO_INMUEBLE = [
        ('', 'Selecciona...'),
        ('local', 'Local comercial'),
        ('oficina', 'Oficina'),
        ('nave', 'Nave industrial'),
        ('terreno', 'Terreno'),
        ('casa_habitacion', 'Casa habitación'),
        ('propio', 'Propiedad propia'),
        ('rentado', 'Rentado'),
    ]
    tipo_inmueble = forms.ChoiceField(
        choices=TIPO_INMUEBLE,
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
        }),
        label="Tipo de inmueble"
    )
    
    tiene_inmueble = forms.ChoiceField(
        choices=[('', 'Selecciona...'), ('si', 'Sí'), ('no', 'No')],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition bg-white'
        }),
        label="¿Tienes propiedad para tu negocio?"
    )
    
    SERVICIOS = [
        ('agua', 'Servicio de agua potable'),
        ('luz', 'Servicio eléctrico'),
        ('internet', 'Internet y telecomunicaciones'),
        ('gas', 'Servicio de gas'),
        ('drenaje', 'Drenaje y alcantarillado'),
        ('telefonia', 'Telefonía fija'),
        ('ninguno', 'Ya tengo todos los servicios'),
    ]
    servicios_necesarios = forms.MultipleChoiceField(
        choices=SERVICIOS,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input w-4 h-4 text-[#991547] border-gray-300 rounded focus:ring-[#991547]'
        }),
        label="¿Qué servicios necesitas contratar?"
    )
    
    PERMISOS = [
        ('licencia_operacion', 'Licencia de operación'),
        ('licencia_construccion', 'Licencia de construcción'),
        ('permiso_ambiental', 'Permiso ambiental'),
        ('proteccion_civil', 'Protección civil'),
        ('uso_suelo', 'Cambio de uso de suelo'),
        ('impacto_urbano', 'Impacto urbano'),
        ('anuncios', 'Permiso para anuncios'),
        ('ninguno', 'No necesito permisos adicionales'),
    ]
    permisos_necesarios = forms.MultipleChoiceField(
        choices=PERMISOS,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input w-4 h-4 text-[#991547] border-gray-300 rounded focus:ring-[#991547]'
        }),
        label="¿Qué permisos necesitas?"
    )
    
    SERVICIOS_ADICIONALES = [
        ('imss', 'Alta en IMSS'),
        ('sat', 'Registro en SAT'),
        ('financiamiento', 'Financiamiento o crédito'),
        ('capacitacion', 'Capacitación empresarial'),
        ('asistencia_tecnica', 'Asistencia técnica'),
        ('registro_marca', 'Registro de marca'),
        ('certificacion', 'Certificación de calidad'),
    ]
    servicios_adicionales = forms.MultipleChoiceField(
        choices=SERVICIOS_ADICIONALES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input w-4 h-4 text-[#991547] border-gray-300 rounded focus:ring-[#991547]'
        }),
        label="¿Qué servicios adicionales requieres?"
    )
    
    actividades = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none transition',
            'rows': 3,
            'placeholder': 'Describe las actividades principales de tu negocio (ej: fabricación de muebles, venta de alimentos, servicios de consultoría, etc.)'
        }),
        label="¿Cuáles son las actividades principales de tu negocio?"
    )