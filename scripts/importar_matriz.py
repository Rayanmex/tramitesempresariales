#!/usr/bin/env python
import os
import sys
import pandas as pd
import re
from datetime import datetime

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.tramites.models import Tramite
from django.db.models import Count

# ============================================================
# FUNCIONES DE LIMPIEZA Y UTILERÍA
# ============================================================

def limpiar(texto):
    """Limpia texto eliminando NaN y espacios"""
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return ''
    return str(texto).strip()

def obtener_valor(row, *nombres):
    """Intenta obtener el valor de una columna por varios nombres posibles"""
    for nombre in nombres:
        if nombre in row.index:
            valor = row[nombre]
            if pd.notna(valor) and str(valor).strip():
                return valor
    return None

def extraer_municipio(texto):
    """Extrae el nombre del municipio del texto"""
    if not texto:
        return ''
    texto = str(texto).upper()
    
    municipios = ['BALANCÁN', 'CENTRO', 'CÁRDENAS', 'COMALCALCO', 'PARAÍSO', 
                  'NACAJUCA', 'CUNDUACÁN', 'MACUSPANA', 'HUIMANGUILLO', 
                  'JALPA DE MÉNDEZ', 'TEAPA', 'CENTLA', 'JONUTA', 
                  'EMILIANO ZAPATA', 'TACOTALPA', 'JALAPA', 'TENOSIQUE']
    
    for m in municipios:
        if m in texto:
            return m.title()
    return ''

def detectar_nivel_gobierno(dependencia, nombre, homoclave):
    """
    Detecta el nivel de gobierno.
    IMPORTANTE: Si no se detecta claramente, se asume ESTATAL (no municipal)
    """
    dependencia = str(dependencia).upper()
    nombre = str(nombre).upper()
    homoclave = str(homoclave).upper()
    
    # ============================================================
    # 1. FEDERAL (prioridad máxima)
    # ============================================================
    palabras_federales = [
        'SAT', 'IMSS', 'INFONAVIT', 
        'SE-', 'FEDERAL', 
        'SECRETARÍA DE ECONOMÍA', 'SECRETARIA DE ECONOMIA',
        'SECRETARÍA DE HACIENDA', 'SECRETARIA DE HACIENDA'
    ]
    for p in palabras_federales:
        if p in dependencia or p in homoclave or p in nombre:
            return 'federal'
    
    # ============================================================
    # 2. ESTATAL (detectar dependencias estatales)
    # ============================================================
    palabras_estatales = [
        # Secretarías Estatales
        'SEMADES', 'SBSCC', 'SOTOP', 'SEMOVI', 'SSYPC',
        'SECRETARÍA DE MEDIO AMBIENTE', 'SECRETARIA DE MEDIO AMBIENTE',
        'SECRETARÍA DE TURISMO', 'SECRETARIA DE TURISMO',
        'SECRETARÍA DE MOVILIDAD', 'SECRETARIA DE MOVILIDAD',
        'SECRETARÍA DE GOBIERNO', 'SECRETARIA DE GOBIERNO',
        'SECRETARÍA DE ADMINISTRACIÓN', 'SECRETARIA DE ADMINISTRACION',
        'SECRETARÍA DE BIENESTAR', 'SECRETARIA DE BIENESTAR',
        'SECRETARÍA DE SEGURIDAD', 'SECRETARIA DE SEGURIDAD',
        'SECRETARÍA DE ORDENAMIENTO', 'SECRETARIA DE ORDENAMIENTO',
        'SABG', 'SAF', 'BUENGOBIERNO',  # Anticorrupción y Buen Gobierno
        
        # Institutos Estatales
        'INSTITUTO DE PROTECCIÓN CIVIL', 'INSTITUTO DE PROTECCION CIVIL',
        'INSTITUTO PARA EL FOMENTO', 'CONSEJO DE CIENCIA',
        'IPCET', 'CCYTET', 'IFAT',  # Siglas de institutos
        
        # Otros organismos estatales
        'SERVICIO ESTATAL DE EMPLEO', 'SEE-2021',
        'APITAB',  # Administración Portuaria Integral de Tabasco
        'CEAS',    # Comisión Estatal de Agua
        'CAV',     # Central de Abasto de Villahermosa
        'TURISMO-2025', 'TURISMO-2024',  # Homoclaves de turismo
    ]
    for p in palabras_estatales:
        if p in dependencia or p in homoclave:
            return 'estatal'
    
    # ============================================================
    # 3. MUNICIPAL (detectar municipios o palabras clave municipales)
    # ============================================================
    municipios = ['BALANCÁN', 'CENTRO', 'CÁRDENAS', 'COMALCALCO', 'PARAÍSO', 
                  'NACAJUCA', 'CUNDUACÁN', 'MACUSPANA', 'HUIMANGUILLO', 
                  'JALPA DE MÉNDEZ', 'TEAPA', 'CENTLA', 'JONUTA', 
                  'EMILIANO ZAPATA', 'TACOTALPA', 'JALAPA', 'TENOSIQUE']
    
    # Si la dependencia contiene un municipio
    for m in municipios:
        if m in dependencia:
            return 'municipal'
    
    # Si contiene palabras clave municipales
    if 'AYUNTAMIENTO' in dependencia or 'MUNICIPAL' in dependencia:
        return 'municipal'
    
    # Códigos municipales comunes
    codigos_municipales = [
        'DF-', 'DTM-', 'DPA-', 'SA-', 'DOOTSM-', 'SCM-', 
        'DDM-', 'CM-', 'DFM-', 'SAS-', 'CMPC-', 'JM-'
    ]
    for c in codigos_municipales:
        if c in homoclave:
            # Verificar que no sea un código estatal que contenga estos caracteres
            if not any(estatal in homoclave for estatal in ['SEMADES', 'TURISMO', 'SOTOP', 'IPCET']):
                return 'municipal'
    
    # ============================================================
    # 4. Si no se detectó nada, asumir ESTATAL (NO municipal)
    # ============================================================
    return 'estatal'

def extraer_costo(texto):
    """Extrae el costo de un texto"""
    if not texto:
        return (False, None, 'MXN', '')
    texto = str(texto)
    tiene_costo = 'Pesos' in texto or '$' in texto or 'Monto' in texto or 'UMA' in texto
    
    moneda = 'MXN'
    if 'USD' in texto or 'dólar' in texto:
        moneda = 'USD'
    
    numeros = re.findall(r'[\d,]+\.?\d*', texto)
    costo_promedio = None
    if numeros:
        try:
            for n in numeros:
                num = float(n.replace(',', ''))
                if 1 <= num <= 1000000:
                    costo_promedio = num
                    break
        except:
            pass
    
    return (tiene_costo, costo_promedio, moneda, texto[:500])

def contar_requisitos(texto):
    """Cuenta el número de requisitos"""
    if not texto:
        return 0
    texto = str(texto)
    items = re.findall(r'[•\-\*]\s*|\d+\.\s*', texto)
    if items:
        return len(items)
    lineas = [l for l in texto.split('\n') if l.strip()]
    return len(lineas) if lineas else 0

def extraer_requisitos_lista(texto):
    """Extrae lista de requisitos como JSON"""
    if not texto:
        return []
    texto = str(texto)
    items = re.findall(r'[•\-\*]\s*([^\n]+)|\d+\.\s*([^\n]+)', texto)
    if items:
        requisitos = []
        for item in items:
            req = item[0] or item[1]
            if req:
                requisitos.append(req.strip())
        return requisitos
    lineas = [l.strip() for l in texto.split('\n') if l.strip()]
    return lineas

def mapear_tipo_tramite(nombre):
    """Mapea el nombre del trámite a un tipo del modelo"""
    nombre = str(nombre).upper()
    tipo_map = {
        'CONSTITUCIÓN': 'constitucion',
        'CONSTITUCION': 'constitucion',
        'REGISTRO': 'constitucion',
        'INSCRIPCIÓN': 'constitucion',
        'INSCRIPCION': 'constitucion',
        'LICENCIA': 'operacion',
        'PERMISO': 'operacion',
        'CONSTANCIA': 'operacion',
        'CERTIFICADO': 'operacion',
        'CERTIFICACIÓN': 'operacion',
        'CERTIFICACION': 'operacion',
        'REVALIDACIÓN': 'operacion',
        'REVALIDACION': 'operacion',
        'TRASPASO': 'operacion',
        'AUTORIZACIÓN': 'operacion',
        'AUTORIZACION': 'operacion',
        'AMBIENTAL': 'ambiental',
        'RESIDUOS': 'ambiental',
        'CONSTRUCCIÓN': 'construccion',
        'CONSTRUCCION': 'construccion',
        'ALINEAMIENTO': 'construccion',
        'PROTECCIÓN': 'seguridad',
        'PROTECCION': 'seguridad',
        'RIESGO': 'seguridad',
        'CIVIL': 'seguridad',
        'PAGO': 'fiscal',
        'PREDIAL': 'fiscal',
        'IMPUESTO': 'fiscal',
        'FISCAL': 'fiscal',
        'TURISMO': 'turismo',
        'INMOBILIARIA': 'inmobiliario',
        'INMOBILIARIO': 'inmobiliario',
        'SOCIAL': 'social',
        'FIERRO': 'propiedad',
        'GANADO': 'propiedad',
        'AGUA': 'servicios',
        'SANEAMIENTO': 'servicios',
        'SALUD': 'salud',
        'SANITARIA': 'salud',
        'EDUCACIÓN': 'educacion',
        'EDUCACION': 'educacion',
        'COMERCIO': 'comercio',
        'LABORAL': 'laboral',
        'TRABAJO': 'laboral',
    }
    
    for key, value in tipo_map.items():
        if key in nombre:
            return value
    return 'otros'

def mapear_sector_economico(actividad):
    """Mapea actividad económica a sector del modelo"""
    if not actividad:
        return 'cualquier'
    actividad = str(actividad).upper()
    
    if any(p in actividad for p in ['AGRICULTURA', 'GANADO', 'PESCA', 'FORESTAL']):
        return 'agropecuario'
    elif any(p in actividad for p in ['CONSTRUCCIÓN', 'CONSTRUCCION']):
        return 'construccion'
    elif any(p in actividad for p in ['COMERCIO', 'VENTA', 'TIENDA']):
        return 'comercial'
    elif any(p in actividad for p in ['TURISMO', 'HOSPEDAJE', 'RESTAURANTE']):
        return 'turismo'
    elif any(p in actividad for p in ['TECNOLOGÍA', 'TECNOLOGIA', 'SOFTWARE']):
        return 'tecnologia'
    elif any(p in actividad for p in ['ENERGÍA', 'ENERGIA', 'PETRÓLEO', 'GAS']):
        return 'energia'
    elif any(p in actividad for p in ['SERVICIO', 'ASESORÍA', 'CONSULTORIA']):
        return 'servicios'
    elif any(p in actividad for p in ['INDUSTRIA', 'MANUFACTURA']):
        return 'industrial'
    return 'cualquier'

def mapear_etapa(texto):
    """Mapea texto a etapa del modelo"""
    if not texto:
        return 'cualquier'
    texto = str(texto).upper()
    
    if any(p in texto for p in ['IDEA', 'PLANEACIÓN', 'PLANEACION', 'PREVIO']):
        return 'idea'
    elif any(p in texto for p in ['CONSTITUCIÓN', 'CONSTITUCION', 'CONFORMACIÓN', 'CONFORMACION']):
        return 'constitucion'
    elif any(p in texto for p in ['EXPANSIÓN', 'EXPANSION', 'MODIFICACIÓN', 'MODIFICACION']):
        return 'expansion'
    elif any(p in texto for p in ['OPERACIÓN', 'OPERACION', 'CONTINUA']):
        return 'operacion'
    return 'cualquier'

# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def main():
    print("="*70)
    print("🚀 IMPORTANDO/ACTUALIZANDO TRÁMITES DESDE MATRIZ")
    print("="*70)
    
    ruta = r"C:\Users\DDEM03\Downloads\matriz.xlsx"
    
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    
    if not os.path.exists(ruta):
        print(f"❌ Archivo no encontrado: {ruta}")
        return
    
    try:
        df = pd.read_excel(ruta, sheet_name='DATA')
        print(f"📊 {len(df)} registros encontrados en hoja 'DATA'")
        print(f"📋 Columnas disponibles: {list(df.columns)}")
    except Exception as e:
        print(f"❌ Error al leer: {e}")
        return
    
    contador = 0
    actualizados = 0
    creados = 0
    errores = []
    homoclaves_procesadas = []
    
    for i, row in df.iterrows():
        try:
            # --- IDENTIFICACIÓN BÁSICA ---
            nombre = limpiar(obtener_valor(row, 'NOMBRE DEL TRÁMITE', 'TraNombre'))
            if not nombre:
                nombre = f'Trámite {i+1}'
            
            homoclave = limpiar(obtener_valor(row, 'HOMOCLAVE', 'TraHomoclave'))
            if not homoclave:
                homoclave = f'TMP-{i:04d}'
            
            if homoclave in homoclaves_procesadas:
                print(f"⚠️ Homoclave duplicada: {homoclave} - se saltará")
                continue
            homoclaves_procesadas.append(homoclave)
            
            # --- DEPENDENCIA ---
            dependencia = limpiar(obtener_valor(row, 'ENTIDAD/DEPENDENCIA', 'DepNombre'))
            if not dependencia:
                dependencia = 'No especificada'
            
            # --- UNIDAD ADMINISTRATIVA ---
            unidad = limpiar(obtener_valor(row, 'UNIDAD ADMINISTRATIVA', 'UniNombre'))
            
            # --- NIVEL DE GOBIERNO (CORREGIDO) ---
            nivel_gobierno = detectar_nivel_gobierno(dependencia, nombre, homoclave)
            
            # --- MUNICIPIO (SOLO PARA MUNICIPALES) ---
            municipio = ''
            if nivel_gobierno == 'municipal':
                municipio = extraer_municipio(dependencia)
                if not municipio:
                    mun_text = limpiar(obtener_valor(row, 'MUNICIPIO', 'Municipio'))
                    municipio = extraer_municipio(mun_text)
                if not municipio:
                    municipio = extraer_municipio(nombre)
            
            # --- DESCRIPCIÓN ---
            descripcion = limpiar(obtener_valor(row, '¿QUÉ EVALÚA?', 'TraDescripcionCiudadana'))
            if not descripcion:
                descripcion = limpiar(obtener_valor(row, '¿Cuándo aplica?', ''))
            if not descripcion:
                descripcion = nombre
            
            descripcion_ciudadana = limpiar(obtener_valor(row, '¿Cuándo aplica?', ''))
            
            # --- REQUISITOS ---
            requisitos_texto = limpiar(obtener_valor(row, 'REQUISITOS', 'ListRequisitos'))
            num_requisitos = contar_requisitos(requisitos_texto)
            requisitos_lista = extraer_requisitos_lista(requisitos_texto)
            
            # --- COSTO ---
            costo_texto = limpiar(obtener_valor(row, 'COSTO', 'TraCosto'))
            tiene_costo, costo_promedio, moneda, desc_costo = extraer_costo(costo_texto)
            
            # --- MODALIDAD ---
            modalidad = limpiar(obtener_valor(row, 'MODALIDAD', 'TraModalidad'))
            es_en_linea = 'en línea' in modalidad.lower() or 'en linea' in modalidad.lower()
            es_presencial = 'presencial' in modalidad.lower()
            
            # --- ATENCIÓN ---
            atencion = limpiar(obtener_valor(row, 'ATENCIÓN', 'TraAtencion'))
            
            # --- PASOS ---
            pasos = limpiar(obtener_valor(row, 'PASOS', 'TraPasos'))
            
            # --- TIEMPO Y VIGENCIA ---
            tiempo = limpiar(obtener_valor(row, 'TIEMPO DE RESOLUCIÓN', 'PlazoMaximo'))
            vigencia = limpiar(obtener_valor(row, 'VIGENCIA', 'TraVigencia'))
            if not vigencia or vigencia == 'NO APLICA':
                vigencia = 'Indefinido'
            
            # --- SOLICITANTES ---
            solicitantes = limpiar(obtener_valor(row, 'SOLICITANTES', 'TraSolicitante'))
            
            # --- URL ---
            url = limpiar(obtener_valor(row, 'LINKS DE CONSULTA', 'CnUrl'))
            
            # --- ACTIVIDAD ECONÓMICA ---
            actividad = limpiar(obtener_valor(row, 'ACTIVIDAD ECONÓMICA VINCULADA', 'TraActividad'))
            
            # --- TIPO DE TRÁMITE ---
            tipo_tramite = mapear_tipo_tramite(nombre)
            
            # --- SECTOR ECONÓMICO ---
            sector_economico = mapear_sector_economico(actividad)
            
            # --- ETAPA ---
            etapa = mapear_etapa(nombre + ' ' + descripcion)
            
            # --- PALABRAS CLAVE ---
            palabras = re.sub(r'[^\w\s]', ' ', nombre)
            palabras_clave = ', '.join(palabras.split()[:8])
            
            # --- PORCENTAJE DIGITAL ---
            porcentaje_digital = 0
            if es_en_linea and es_presencial:
                porcentaje_digital = 50
            elif es_en_linea:
                porcentaje_digital = 80
            elif es_presencial:
                porcentaje_digital = 20
            
            # --- APLICA A PERSONAS ---
            aplica_persona_fisica = 'Interesado' in solicitantes or 'Persona Física' in solicitantes or not solicitantes
            aplica_persona_moral = 'Representante legal' in solicitantes or 'Persona Moral' in solicitantes
            
            # --- REGLAS DE ASIGNACIÓN ---
            reglas = {}
            if 'ambiental' in tipo_tramite or 'AMBIENTAL' in nombre:
                reglas['requiere_licencia_ambiental'] = True
            if 'CONSTRUCCIÓN' in nombre or 'CONSTRUCCION' in nombre:
                reglas['requiere_permiso_construccion'] = True
            if 'PROTECCIÓN' in nombre or 'PROTECCION' in nombre or 'RIESGO' in nombre:
                reglas['requiere_proteccion_civil'] = True
            
            # ============================================================
            # CREAR O ACTUALIZAR
            # ============================================================
            defaults = {
                'nombre': nombre[:500],
                'descripcion': descripcion[:2000],
                'descripcion_ciudadana': descripcion_ciudadana[:2000] if descripcion_ciudadana else descripcion[:2000],
                'nivel_gobierno': nivel_gobierno,
                'entidad': 'Tabasco' if nivel_gobierno != 'federal' else '',
                'municipio': municipio[:100] if municipio else '',
                'dependencia': dependencia[:300],
                'unidad_administrativa': unidad[:300],
                'siglas_dependencia': '',
                'tipo_tramite': tipo_tramite,
                'aplica_persona_fisica': aplica_persona_fisica,
                'aplica_persona_moral': aplica_persona_moral,
                'sector_economico': sector_economico,
                'etapa_requerida': etapa,
                'palabras_clave': palabras_clave[:500],
                'reglas_asignacion': reglas,
                'tiene_costo': tiene_costo,
                'costo_promedio': costo_promedio,
                'moneda': moneda,
                'descripcion_costo': desc_costo[:500] if desc_costo else '',
                'tiempo_promedio_resolucion': tiempo[:100],
                'vigencia': vigencia[:100],
                'plazo_maximo': tiempo[:100],
                'requisitos_documentacion': requisitos_lista,
                'num_requisitos': num_requisitos,
                'requisitos_texto': requisitos_texto[:2000],
                'es_en_linea': es_en_linea,
                'url_tramite': url[:500],
                'es_presencial': es_presencial,
                'lugar_atencion': atencion[:500],
                'porcentaje_digital': porcentaje_digital,
                'frecuencia_anual': 1 if 'ANUAL' in vigencia.upper() else None,
                'activo': True,
            }
            
            tramite, created = Tramite.objects.update_or_create(
                homoclave=homoclave,
                defaults=defaults
            )
            
            if created:
                creados += 1
                estado = "🆕 NUEVO"
            else:
                actualizados += 1
                estado = "🔄 ACTUALIZADO"
            
            contador += 1
            
            # Mostrar información detallada para depuración
            municipio_mostrar = tramite.municipio if tramite.municipio else '—'
            print(f"{estado} [{contador}] {tramite.homoclave[:20]:<20} | {tramite.nivel_gobierno:<10} | {municipio_mostrar:<12} | {tramite.nombre[:35]}")
            
        except Exception as e:
            homoclave_actual = homoclave if 'homoclave' in locals() else 'N/A'
            error_msg = f"❌ Error fila {i+1} ({homoclave_actual}): {str(e)[:80]}"
            print(error_msg)
            errores.append(error_msg)
    
    # ============================================================
    # RESUMEN FINAL
    # ============================================================
    print("\n" + "="*70)
    print("📊 RESUMEN DE IMPORTACIÓN")
    print("="*70)
    print(f"📝 Total procesados: {contador}")
    print(f"🆕 Nuevos trámites: {creados}")
    print(f"🔄 Trámites actualizados: {actualizados}")
    print(f"❌ Errores: {len(errores)}")
    
    # ============================================================
    # ESTADÍSTICAS DETALLADAS
    # ============================================================
    print("\n📊 TRÁMITES POR NIVEL DE GOBIERNO:")
    niveles = Tramite.objects.values('nivel_gobierno').annotate(total=Count('id'))
    for n in niveles:
        nombre_nivel = {
            'federal': '🇲🇽 Federal',
            'estatal': '🏛️ Estatal',
            'municipal': '🏙️ Municipal'
        }.get(n['nivel_gobierno'], n['nivel_gobierno'])
        print(f"  - {nombre_nivel}: {n['total']}")
    
    print("\n📊 TRÁMITES MUNICIPALES POR MUNICIPIO:")
    municipales = Tramite.objects.filter(nivel_gobierno='municipal').values('municipio').annotate(
        total=Count('id')
    ).order_by('-total')
    for m in municipales:
        nombre = m['municipio'] if m['municipio'] else 'Sin municipio'
        print(f"  - {nombre}: {m['total']}")
    
    print("\n📊 TRÁMITES ESTATALES POR DEPENDENCIA:")
    estatales = Tramite.objects.filter(nivel_gobierno='estatal').values('dependencia').annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    for d in estatales:
        nombre = d['dependencia'] if d['dependencia'] else 'Sin dependencia'
        print(f"  - {nombre[:40]}: {d['total']}")
    
    print(f"\n🎉 Total trámites en el sistema: {Tramite.objects.count()}")
    print("="*70)

if __name__ == "__main__":
    main()