from django import forms
from apps.tramites.models import PerfilInversionista  # <-- Cambiado
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

class LoginForm(forms.Form):
    """Formulario de inicio de sesión"""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Correo electrónico o usuario'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Contraseña'
        })
    )


class RegistroEmpresarioForm(forms.Form):
    """Formulario de registro para empresarios"""
    
    nombre = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Nombre completo'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'correo@ejemplo.com'
        })
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': '99 9999 9999'
        })
    )
    password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Contraseña (mínimo 6 caracteres)'
        })
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Confirmar contraseña'
        })
    )
    
    # Campos adicionales del perfil
    tipo_persona = forms.ChoiceField(
        choices=[('fisica', 'Persona Física'), ('moral', 'Persona Moral')],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none'
        })
    )
    giro_negocio = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Ej: Restaurante, Tienda de ropa, etc.'
        })
    )
    sector = forms.ChoiceField(
        choices=[('industrial', 'Industrial'), ('comercial', 'Comercial'), 
                 ('servicios', 'Servicios'), ('agropecuario', 'Agropecuario'),
                 ('turismo', 'Turismo'), ('tecnologia', 'Tecnología'),
                 ('construccion', 'Construcción'), ('energia', 'Energía'),
                 ('cualquier', 'Cualquier sector')],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none'
        })
    )
    tamano_empresa = forms.ChoiceField(
        choices=[('micro', 'Microempresa'), ('pequena', 'Pequeña empresa'),
                 ('mediana', 'Mediana empresa'), ('grande', 'Gran empresa'),
                 ('cualquier', 'Cualquier tamaño')],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none'
        })
    )
    etapa_negocio = forms.ChoiceField(
        choices=[('idea', 'Idea / Planeación'), ('constitucion', 'Constitución legal'),
                 ('operacion', 'En operación'), ('expansion', 'Expansión'),
                 ('cualquier', 'Cualquier etapa')],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none'
        })
    )
    entidad = forms.CharField(
        initial='Tabasco',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none'
        })
    )
    municipio = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-[#991547] outline-none',
            'placeholder': 'Ej: Centro, Cárdenas, etc.'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo electrónico ya está registrado')
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Las contraseñas no coinciden')
        
        return cleaned_data
    
    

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
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '99 9999 9999'}),
            'giro_negocio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Restaurante, Tienda de ropa, etc.'}),
            'entidad': forms.Select(attrs={'class': 'form-control'}),
            'municipio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Centro, Cárdenas, etc.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Opciones para los selects
        self.fields['tipo_persona'].widget = forms.Select(
            attrs={'class': 'form-control'},
            choices=[('', 'Selecciona tipo de persona'), ('fisica', 'Persona Física'), ('moral', 'Persona Moral')]
        )
        self.fields['sector'].widget = forms.Select(
            attrs={'class': 'form-control'},
            choices=[('', 'Selecciona sector'), 
                    ('industrial', 'Industrial'), ('comercial', 'Comercial'), 
                    ('servicios', 'Servicios'), ('agropecuario', 'Agropecuario'),
                    ('turismo', 'Turismo'), ('tecnologia', 'Tecnología'),
                    ('construccion', 'Construcción'), ('energia', 'Energía')]
        )
        self.fields['tamano_empresa'].widget = forms.Select(
            attrs={'class': 'form-control'},
            choices=[('', 'Tamaño de empresa'),
                    ('micro', 'Microempresa (1-5 empleados)'),
                    ('pequena', 'Pequeña empresa (6-30 empleados)'),
                    ('mediana', 'Mediana empresa (31-100 empleados)'),
                    ('grande', 'Gran empresa (más de 100 empleados)')]
        )
        self.fields['etapa_negocio'].widget = forms.Select(
            attrs={'class': 'form-control'},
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
    # 1. ¿Qué tipo de inmueble ocuparás?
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
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Tipo de inmueble"
    )
    
    # 2. ¿Tienes terreno/local propio?
    tiene_inmueble = forms.ChoiceField(
        choices=[('', 'Selecciona...'), ('si', 'Sí'), ('no', 'No')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="¿Tienes propiedad para tu negocio?"
    )
    
    # 3. ¿Qué servicios necesitas?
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
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label="¿Qué servicios necesitas contratar?"
    )
    
    # 4. ¿Requieres permisos especiales?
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
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label="¿Qué permisos necesitas?"
    )
    
    # 5. ¿Requieres algún servicio adicional?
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
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label="¿Qué servicios adicionales requieres?"
    )
    
    # 6. Actividades específicas
    actividades = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Describe las actividades principales de tu negocio (ej: fabricación de muebles, venta de alimentos, servicios de consultoría, etc.)'
        }),
        label="¿Cuáles son las actividades principales de tu negocio?"
    )