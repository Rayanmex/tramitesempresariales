from django import forms
from django.contrib.auth.models import User
from apps.tramites.models import PerfilInversionista
from .models import FormularioEmprendedor
from django.core.validators import MaxValueValidator, MinValueValidator

# ========== REGISTRO RÁPIDO ==========
class RegistroRapidoForm(forms.Form):
    nombre = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Tu nombre completo'
        }),
        label='Nombre completo'
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'tu@correo.com'
        }),
        label='Correo electrónico'
    )
    password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Mínimo 6 caracteres'
        }),
        label='Contraseña'
    )
    confirm_password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Repite tu contraseña'
        }),
        label='Confirmar contraseña'
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo ya está registrado')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('Este correo ya está registrado')
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Las contraseñas no coinciden')
        return cleaned_data


# ========== PERFIL EMPRENDEDOR ==========
class PerfilEmprendedorForm(forms.ModelForm):
    """Formulario para completar el perfil del emprendedor"""
    
    class Meta:
        model = PerfilInversionista
        fields = [
            'nombre', 'email', 'telefono', 'tipo_persona',
            'giro_negocio', 'sector', 'tamano_empresa',
            'etapa_negocio', 'entidad', 'municipio'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'Nombre completo'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'correo@ejemplo.com',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': '55 1234 5678'
            }),
            'tipo_persona': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
            }),
            'giro_negocio': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'Ej: Comercio, Servicios, Industria...'
            }),
            'sector': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
            }),
            'tamano_empresa': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
            }),
            'etapa_negocio': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
            }),
            'entidad': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'value': 'Tabasco'
            }),
            'municipio': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': 'Municipio donde operará tu negocio'
            }),
        }


class Paso1DatosGeneralesForm(forms.ModelForm):
    """Paso 1: Datos Generales del Proyecto"""
    
    municipio = forms.ChoiceField(
        choices=[('', 'Selecciona un municipio de Tabasco')],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='Municipio de Tabasco'
    )
    
    sector = forms.ChoiceField(
        choices=[('', 'Selecciona un sector')],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='Sector económico'
    )
    
    giro = forms.ChoiceField(
        choices=[('', 'Selecciona un giro')],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='Giro de tu negocio'
    )
    
    class Meta:
        model = FormularioEmprendedor
        fields = ['nombre_proyecto', 'municipio', 'sector', 'giro']
        widgets = {
            'nombre_proyecto': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
                'placeholder': '¿Con qué nombre identificaremos tu proyecto?'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        MUNICIPIOS_TABASCO = [
            ('Balancán', 'Balancán'),
            ('Cárdenas', 'Cárdenas'),
            ('Centla', 'Centla'),
            ('Centro', 'Centro (Villahermosa)'),
            ('Comalcalco', 'Comalcalco'),
            ('Cunduacán', 'Cunduacán'),
            ('Emiliano Zapata', 'Emiliano Zapata'),
            ('Huimanguillo', 'Huimanguillo'),
            ('Jalapa', 'Jalapa'),
            ('Jalpa de Méndez', 'Jalpa de Méndez'),
            ('Jonuta', 'Jonuta'),
            ('Macuspana', 'Macuspana'),
            ('Nacajuca', 'Nacajuca'),
            ('Paraíso', 'Paraíso'),
            ('Tacotalpa', 'Tacotalpa'),
            ('Teapa', 'Teapa'),
            ('Tenosique', 'Tenosique'),
        ]
        self.fields['municipio'].choices = [('', 'Selecciona un municipio de Tabasco')] + MUNICIPIOS_TABASCO
        
        SECTORES = [
            ('aeroespacial', 'Aeroespacial'),
            ('agroindustria', 'Agroindustria'),
            ('automotriz', 'Automotriz'),
            ('comercio', 'Comercio'),
            ('construccion', 'Construcción e infraestructura'),
            ('dispositivos_medicos', 'Dispositivos Médicos'),
            ('energetico', 'Energético'),
            ('farmaceutico', 'Industria Farmacéutica'),
            ('logistica', 'Logística'),
            ('mineria', 'Minería'),
            ('otros', 'Otros'),
            ('petroquimica', 'Industria Química y Petroquímica'),
            ('semiconductores', 'Semiconductores'),
            ('servicios', 'Servicios'),
            ('tecnologia', 'Tecnologías de la información'),
            ('textil', 'Textil y confección'),
            ('turismo', 'Turismo'),
        ]
        self.fields['sector'].choices = [('', 'Selecciona un sector')] + SECTORES
        
        GIROS = [
            ('comercial', 'Comercial'),
            ('industrial', 'Industrial'),
            ('servicios', 'Servicios'),
        ]
        self.fields['giro'].choices = [('', 'Selecciona un giro')] + GIROS
        
        if self.instance and self.instance.pk:
            if self.instance.municipio:
                self.fields['municipio'].initial = self.instance.municipio
            if self.instance.sector:
                self.fields['sector'].initial = self.instance.sector
            if self.instance.giro:
                self.fields['giro'].initial = self.instance.giro


class Paso2EmpresaForm(forms.ModelForm):
    """Paso 2: Información de la Empresa"""
    
    tipo_operacion = forms.ChoiceField(
        choices=[
            ('empresa', 'Como empresa (separar responsabilidades)'),
            ('persona', 'Como persona (a tu nombre)'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cómo quieres operar?',
        required=True,
    )
    
    constitucion = forms.ChoiceField(
        choices=[
            ('ya_constituida', 'Ya estoy constituida'),
            ('me_quiero_constituir', 'Me quiero constituir'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu negocio ya está constituido o deseas constituirlo?',
        required=True,
    )
    
    tipo_empresa = forms.ChoiceField(
        choices=[
            ('', 'Selecciona un tipo de empresa'),
            ('sas', 'Sociedad por Acciones Simplificadas (en línea y en menos de 24 horas)'),
            ('snc', 'Sociedad en nombre colectivo'),
            ('scs', 'Sociedad en comandita simple'),
            ('srl', 'Sociedad de responsabilidad limitada'),
            ('sa', 'Sociedad anónima'),
            ('sca', 'Sociedad en comandita por acciones'),
            ('cooperativa', 'Sociedad cooperativa'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='¿Qué tipo de empresa?'
    )
    
    tamano_empresa = forms.ChoiceField(
        choices=[
            ('', 'Selecciona el tamaño'),
            ('micro', 'Microempresa (1-10 empleados)'),
            ('pequena', 'Pequeña empresa (11-50 empleados)'),
            ('mediana', 'Mediana empresa (51-250 empleados)'),
            ('grande', 'Gran empresa (251+ empleados)'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='Tamaño de empresa'
    )
    
    inversion_extranjera = forms.ChoiceField(
        choices=[
            ('si', 'Sí, contará con inversión extranjera'),
            ('no', 'No, no contará con inversión extranjera'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu empresa contará con inversión extranjera/neutra?',
        required=True,
    )
    
    porcentaje_inversion_extranjera = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=100,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        widget=forms.HiddenInput(),
        label='Porcentaje de inversión extranjera',
        help_text='Arrastra el slider para seleccionar el porcentaje'
    )
    
    # ✅ CAMBIO 1: De CheckboxSelectMultiple a RadioSelect (solo una opción)
    # apps/ruta_emprendedor/forms.py - Actualizar Paso2EmpresaForm

    # En el campo actividades_especificas, cambiar las choices para que NO tenga "--- Selecciona una actividad ---"
    # Debe quedar así:

    actividades_especificas = forms.ChoiceField(
        choices=[
            ('transporte_terrestre', 'Transporte terrestre nacional de pasajeros, turismo y carga'),
            ('banca_desarrollo', 'Instituciones de banca de desarrollo'),
            ('servicios_profesionales', 'Prestación de servicios profesionales y técnicos'),
            ('cooperativas', 'Cooperativas de Producción'),
            ('explosivos', 'Fabricación y Venta de Explosivos y Armas'),
            ('periodicos', 'Impresión y Publicación de Periódicos'),
            ('tierras_agricolas', 'Acciones series T de Sociedad que tengan propiedad de Tierras Agrícolas, Ganaderas y Forestales'),
            ('pesca', 'Pesca en Aguas Nacionales'),
            ('administracion_portuaria', 'Administración Portuaria'),
            ('pilotaje', 'Servicios Portuarios de Pilotaje'),
            ('navieras', 'Sociedades Navieras'),
            ('combustibles', 'Suministro de Combustibles'),
            ('radiodifusion', 'Radiodifusión'),
            ('transporte_aereo', 'Transporte Aéreo'),
            ('servicios_portuarios', 'Servicios portuarios a las Embarcaciones para Navegación Interior'),
            ('trafico_altura', 'Explotación de Embarcaciones en Tráfico de Altura'),
            ('aerodromos', 'Concesionarias de Aeródromos'),
            ('educacion_privada', 'Servicios Privados de Educación'),
            ('servicios_legales', 'Servicios Legales'),
            ('vias_ferreas', 'Vías Férreas'),
            ('ninguna', 'Ninguna de las anteriores'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu empresa realizará alguna de las siguientes actividades?',
        required=False,
        initial=None  # No hay opción por defecto
    )
    
    def clean(self):
        cleaned_data = super().clean()
        inversion_extranjera = cleaned_data.get('inversion_extranjera')
        porcentaje = cleaned_data.get('porcentaje_inversion_extranjera')
        tipo_operacion = cleaned_data.get('tipo_operacion')
        constitucion = cleaned_data.get('constitucion')
        
        if not tipo_operacion:
            self.add_error('tipo_operacion', 'Este campo es obligatorio')
        
        if not constitucion:
            self.add_error('constitucion', 'Este campo es obligatorio')
        
        if inversion_extranjera == 'si':
            if porcentaje is None or porcentaje <= 0:
                self.add_error('porcentaje_inversion_extranjera', 
                    'Este campo es obligatorio si tu empresa tiene inversión extranjera')
            elif porcentaje > 100:
                self.add_error('porcentaje_inversion_extranjera', 
                    'El porcentaje no puede ser mayor a 100')
        elif inversion_extranjera == 'no':
            if porcentaje and porcentaje > 0:
                self.add_error('porcentaje_inversion_extranjera', 
                    'Si no hay inversión extranjera, el porcentaje debe ser 0')
        
        return cleaned_data
    
    class Meta:
        model = FormularioEmprendedor
        fields = [
            'tipo_operacion', 'constitucion', 'tipo_empresa',
            'tamano_empresa', 'inversion_extranjera', 'porcentaje_inversion_extranjera',
            'actividades_especificas'
        ]


# ========== PASO 3: INFRAESTRUCTURA Y CONSTRUCCIÓN ==========
class Paso3InfraestructuraForm(forms.ModelForm):
    """Paso 3: Infraestructura y Construcción"""
    
    tiene_espacio_fisico = forms.ChoiceField(
        choices=[
            ('si', 'Sí, tendré un espacio físico'),
            ('no', 'No, solo operaré de manera virtual o desde casa'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tendrás un espacio físico para comercializar tus productos o brindar tus servicios?',
        required=True,
    )
    
    horario_unico = forms.ChoiceField(
        choices=[
            ('si', 'Usar el mismo horario para todos los días'),
            ('no', 'Definir horarios específicos'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='Usar el mismo horario para todos los días',
        required=True,
    )
    
    # ✅ CAMBIO 2: Mejorar campos de hora con type="time"
    horario_apertura = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'type': 'time',
            'step': '300',  # 5 minutos
        }),
        label='Hora de apertura',
        help_text='Selecciona la hora de apertura'
    )
    
    horario_cierre = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'type': 'time',
            'step': '300',  # 5 minutos
        }),
        label='Hora de cierre',
        help_text='Selecciona la hora de cierre'
    )
    
    horarios_especificos = forms.JSONField(
        required=False,
        widget=forms.HiddenInput(),
        label='Horarios específicos por día'
    )
    
    superficie = forms.IntegerField(
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Ej: 25',
            'step': '1'
        }),
        label='Superficie del establecimiento (m²)',
        help_text='Especifica el tamaño de tu local o espacio físico en metros cuadrados (solo números).'
    )
    
    aforo = forms.IntegerField(
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Ej: 2',
            'step': '1'
        }),
        label='Aforo del establecimiento (personas)',
        help_text='Indica el número máximo de personas que pueden estar dentro de tu local al mismo tiempo (solo números).'
    )
    
    requiere_construccion = forms.ChoiceField(
        choices=[
            ('si', 'Sí, incluye construcción'),
            ('no', 'No, no hay construcción'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto contempla alguna construcción o remodelación?',
        required=True,
    )
    
    requiere_remodelacion = forms.ChoiceField(
        choices=[
            ('si', 'Sí, incluye remodelación'),
            ('no', 'No, no hay remodelación'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Incluye remodelación?',
        required=False
    )
    
    modificaciones = forms.ChoiceField(
        choices=[
            ('', 'Selecciona el tipo de modificación'),
            ('menores', 'Modificaciones menores'),
            ('mayores', 'Modificaciones mayores'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='¿Qué tipo de modificaciones planeas hacer?',
        required=False
    )
    
    es_obra_nueva = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Es una obra nueva?',
        required=False
    )
    
    licencia_uso_suelo = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cuentas con Licencia de uso de suelo o certificado de uso de suelo?',
        required=False
    )
    
    multiple_predios = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto abarcará más de un predio?',
        required=False
    )
    
    desequilibrio_ecologico = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto generará desequilibrios ecológicos?',
        required=False
    )
    
    zona_federal = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto se ubicará en una zona federal?',
        required=False
    )
    
    zona_arqueologica = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto se ubicará en una zona arqueológica?',
        required=False
    )
    
    centro_historico = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto se ubicará en Centro Histórico?',
        required=False
    )
    
    afecta_transito = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto afectará el tránsito vehicular de las vialidades aledañas?',
        required=False
    )
    
    afecta_social_urbano = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto podría afectar algún aspecto social o urbano en el entorno del mismo?',
        required=False
    )
    
    requiere_poda_tala = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto requiere Poda y Tala?',
        required=False
    )
    
    def clean(self):
        cleaned_data = super().clean()
        tiene_espacio_fisico = cleaned_data.get('tiene_espacio_fisico')
        superficie = cleaned_data.get('superficie')
        aforo = cleaned_data.get('aforo')
        requiere_construccion = cleaned_data.get('requiere_construccion')
        horario_unico = cleaned_data.get('horario_unico')
        horario_apertura = cleaned_data.get('horario_apertura')
        horario_cierre = cleaned_data.get('horario_cierre')
        horarios_especificos = cleaned_data.get('horarios_especificos')
        
        if not tiene_espacio_fisico:
            self.add_error('tiene_espacio_fisico', 'Este campo es obligatorio')
        
        if not requiere_construccion:
            self.add_error('requiere_construccion', 'Este campo es obligatorio')
        
        if not horario_unico:
            self.add_error('horario_unico', 'Este campo es obligatorio')
        
        if tiene_espacio_fisico == 'si':
            if not superficie or superficie <= 0:
                self.add_error('superficie', 
                    'La superficie es obligatoria si tienes un espacio físico')
            if not aforo or aforo <= 0:
                self.add_error('aforo', 
                    'El aforo es obligatorio si tienes un espacio físico')
        else:
            if superficie and superficie > 0:
                self.add_error('superficie', 
                    'No puedes especificar superficie si no tienes espacio físico')
            if aforo and aforo > 0:
                self.add_error('aforo', 
                    'No puedes especificar aforo si no tienes espacio físico')
        
        if horario_unico == 'si':
            if not horario_apertura:
                self.add_error('horario_apertura', 'La hora de apertura es obligatoria')
            if not horario_cierre:
                self.add_error('horario_cierre', 'La hora de cierre es obligatoria')
            if horario_apertura and horario_cierre and horario_apertura >= horario_cierre:
                self.add_error('horario_cierre', 'La hora de cierre debe ser después de la apertura')
        elif horario_unico == 'no':
            if not horarios_especificos or len(horarios_especificos) == 0:
                self.add_error('horarios_especificos', 'Debes definir horarios específicos por día')
        
        if requiere_construccion == 'si':
            child_fields = [
                'requiere_remodelacion', 'es_obra_nueva', 'licencia_uso_suelo',
                'multiple_predios', 'desequilibrio_ecologico', 'zona_federal',
                'zona_arqueologica', 'centro_historico', 'afecta_transito',
                'afecta_social_urbano', 'requiere_poda_tala'
            ]
            for field_name in child_fields:
                value = cleaned_data.get(field_name)
                if not value or value == '':
                    self.add_error(field_name, 
                        f'Este campo es obligatorio si seleccionaste que hay construcción')
        
        return cleaned_data
    
    class Meta:
        model = FormularioEmprendedor
        fields = [
            'tiene_espacio_fisico', 'horario_unico', 'horario_apertura', 
            'horario_cierre', 'horarios_especificos', 'superficie', 'aforo',
            'requiere_construccion', 'requiere_remodelacion', 'modificaciones',
            'es_obra_nueva', 'licencia_uso_suelo', 'multiple_predios',
            'desequilibrio_ecologico', 'zona_federal', 'zona_arqueologica',
            'centro_historico', 'afecta_transito', 'afecta_social_urbano',
            'requiere_poda_tala'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        dependent_fields = [
            'requiere_remodelacion', 'modificaciones',
            'es_obra_nueva', 'licencia_uso_suelo', 'multiple_predios',
            'desequilibrio_ecologico', 'zona_federal', 'zona_arqueologica',
            'centro_historico', 'afecta_transito', 'afecta_social_urbano',
            'requiere_poda_tala'
        ]
        for field_name in dependent_fields:
            self.fields[field_name].required = False


# ========== PASO 4: OPERACIÓN Y PERSONAL ==========
class Paso4OperacionForm(forms.ModelForm):
    """Paso 4: Operación y Personal"""
    
    tiene_personal = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Contarás con personas a tu cargo?',
        required=True,
    )
    
    num_empleados = forms.IntegerField(
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition',
            'placeholder': 'Ej: 1'
        }),
        label='¿Cuántas personas trabajadoras tendrás a tu cargo?',
        help_text='Indica cuántas personas contratarás o colaborarán formalmente en tu negocio.'
    )
    
    alta_imss = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cuentas con tu alta patronal ante el IMSS?',
        required=False
    )
    
    alta_fonacot = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cuentas con tu alta como persona empleadora ante el FONACOT?',
        required=False
    )
    
    ya_operando = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu empresa ya se encuentra operando?',
        required=True,
    )
    
    registro_estatal_contribuyentes = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cuentas con registro estatal de contribuyentes?',
        required=False
    )
    
    programa_proteccion_civil = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Cuentas con Programa de Protección Civil autorizado?',
        required=False
    )
    
    venta_bebidas_alcoholicas = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tendrás venta de bebidas alcohólicas?',
        required=True,
    )
    
    tipo_venta_alcohol = forms.ChoiceField(
        choices=[
            ('', 'Selecciona una opción'),
            ('envase_cerrado', 'Envase cerrado, sin consumo en el lugar'),
            ('envase_abierto_alimentos', 'Envase abierto con alimentos (venta acompañada de comida)'),
            ('envase_abierto_sin_alimentos', 'Envase abierto sin alimentos (venta sin acompañamiento de comida)'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='¿Qué tipo de bebidas alcohólicas venderás?',
        required=False,
        help_text='Para obtener tu Licencia de bebidas alcohólicas deberás acudir al municipio correspondiente.'
    )
    
    genera_residuos = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu negocio generará residuos?',
        required=True,
    )
    
    residuos_alimentos = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Los residuos que generará son derivados de alimentos?',
        required=False
    )
    
    requiere_anuncios = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Necesitarás anuncios publicitarios?',
        required=True,
    )
    
    # ✅ CAMBIO 3: De CheckboxSelectMultiple a RadioSelect (solo una opción)
    tipo_anuncios = forms.ChoiceField(
        choices=[
            ('perifoneo', 'Perifoneo'),
            ('volantes', 'Volantes'),
            ('pancartas', 'Pancartas y pendones'),
            ('toldos', 'Toldos'),
            ('otro', 'Otro tipo'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Qué tipo de anuncios publicitarios?',
        required=False
    )
    
    tipo_anuncio_temporal = forms.ChoiceField(
        choices=[
            ('', 'Selecciona una opción'),
            ('temporal', 'Temporal'),
            ('permanente', 'Permanente'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#991547] focus:border-transparent transition'
        }),
        label='Tipo de anuncio',
        required=False
    )
    
    def clean(self):
        cleaned_data = super().clean()
        tiene_personal = cleaned_data.get('tiene_personal')
        num_empleados = cleaned_data.get('num_empleados')
        ya_operando = cleaned_data.get('ya_operando')
        venta_bebidas = cleaned_data.get('venta_bebidas_alcoholicas')
        genera_residuos = cleaned_data.get('genera_residuos')
        requiere_anuncios = cleaned_data.get('requiere_anuncios')
        
        if not tiene_personal:
            self.add_error('tiene_personal', 'Este campo es obligatorio')
        
        if not ya_operando:
            self.add_error('ya_operando', 'Este campo es obligatorio')
        
        if not venta_bebidas:
            self.add_error('venta_bebidas_alcoholicas', 'Este campo es obligatorio')
        
        if not genera_residuos:
            self.add_error('genera_residuos', 'Este campo es obligatorio')
        
        if not requiere_anuncios:
            self.add_error('requiere_anuncios', 'Este campo es obligatorio')
        
        if tiene_personal == 'si' and (not num_empleados or num_empleados <= 0):
            self.add_error('num_empleados', 
                'Debes especificar el número de empleados si tienes personal a tu cargo')
        
        if ya_operando == 'si':
            if not cleaned_data.get('registro_estatal_contribuyentes'):
                self.add_error('registro_estatal_contribuyentes', 
                    'Este campo es obligatorio si tu empresa ya está operando')
            if not cleaned_data.get('programa_proteccion_civil'):
                self.add_error('programa_proteccion_civil', 
                    'Este campo es obligatorio si tu empresa ya está operando')
        
        if venta_bebidas == 'si':
            if not cleaned_data.get('tipo_venta_alcohol'):
                self.add_error('tipo_venta_alcohol', 
                    'Este campo es obligatorio si vendes bebidas alcohólicas')
        
        if genera_residuos == 'si':
            if not cleaned_data.get('residuos_alimentos'):
                self.add_error('residuos_alimentos', 
                    'Este campo es obligatorio si generas residuos')
        
        if requiere_anuncios == 'si':
            tipo_anuncios = cleaned_data.get('tipo_anuncios')
            if not tipo_anuncios or tipo_anuncios == '':
                self.add_error('tipo_anuncios', 
                    'Este campo es obligatorio si necesitas anuncios publicitarios')
            if not cleaned_data.get('tipo_anuncio_temporal'):
                self.add_error('tipo_anuncio_temporal', 
                    'Este campo es obligatorio si necesitas anuncios publicitarios')
        
        return cleaned_data
    
    class Meta:
        model = FormularioEmprendedor
        fields = [
            'tiene_personal', 'num_empleados', 'alta_imss', 'alta_fonacot',
            'ya_operando', 'registro_estatal_contribuyentes', 'programa_proteccion_civil',
            'venta_bebidas_alcoholicas', 'tipo_venta_alcohol',
            'genera_residuos', 'residuos_alimentos',
            'requiere_anuncios', 'tipo_anuncios', 'tipo_anuncio_temporal'
        ]


# ========== PASO 5: IMPACTO AMBIENTAL Y REGULATORIO ==========
class Paso5AmbientalForm(forms.ModelForm):
    """Paso 5: Impacto Ambiental y Regulatorio"""
    
    genera_emisiones = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu proyecto generará emisiones de gases a la atmósfera y aguas residuales?',
        required=True,
    )
    
    co2_25000 = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu empresa generará más de 25,000 toneladas de dióxido de carbono?',
        required=False
    )
    
    residuos_10ton = forms.ChoiceField(
        choices=[
            ('si', 'Sí'),
            ('no', 'No'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label='¿Tu empresa generará más de 10 toneladas anuales de residuos de sólidos urbanos o residuos especiales?',
        required=False
    )
    
    def clean(self):
        cleaned_data = super().clean()
        genera_emisiones = cleaned_data.get('genera_emisiones')
        
        if not genera_emisiones:
            self.add_error('genera_emisiones', 'Este campo es obligatorio')
        
        if genera_emisiones == 'si':
            co2 = cleaned_data.get('co2_25000')
            residuos = cleaned_data.get('residuos_10ton')
            
            if not co2 or co2 == '':
                self.add_error('co2_25000', 
                    'Este campo es obligatorio si generas emisiones')
            if not residuos or residuos == '':
                self.add_error('residuos_10ton', 
                    'Este campo es obligatorio si generas emisiones')
        
        return cleaned_data
    
    class Meta:
        model = FormularioEmprendedor
        fields = ['genera_emisiones', 'co2_25000', 'residuos_10ton']