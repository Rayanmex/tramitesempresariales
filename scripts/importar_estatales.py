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

def limpiar(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return ''
    return str(texto).strip()

def limpiar_numero(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return None
    try:
        return float(str(texto).replace(',', '').strip())
    except:
        return None

def limpiar_booleano(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return False
    texto = str(texto).upper().strip()
    return texto == 'VERDADERO' or texto == 'TRUE' or texto == '1'

def mapear_nivel_gobierno(dependencia):
    dependencia = str(dependencia).upper()
    if 'FEDERAL' in dependencia or 'SAT' in dependencia or 'IMSS' in dependencia:
        return 'federal'
    if 'MUNICIPAL' in dependencia or 'AYUNTAMIENTO' in dependencia:
        return 'municipal'
    return 'estatal'

def mapear_tipo_tramite(texto):
    texto = str(texto).upper()
    mapa = {
        'CONSTANCIA': 'constitucion',
        'CONVENIO': 'convenio',
        'EXAMEN': 'examen',
        'CERTIFICACIÓN': 'certificacion',
        'CERTIFICACION': 'certificacion',
        'INSCRIPCIÓN': 'inscripcion',
        'INSCRIPCION': 'inscripcion',
        'ASESORÍA': 'asesoria',
        'ASESORIA': 'asesoria',
        'SOCIAL': 'social',
        'ENTREGA DE APOYO': 'social',
        'INSCRIPCIÓN': 'inscripcion',
        'CERTIFICACIÓN': 'certificacion',
        'OTRO': 'otros',
    }
    for key, value in mapa.items():
        if key in texto:
            return value
    return 'otros'

def mapear_tipo_persona(texto):
    texto = str(texto).upper()
    if 'FISICA' in texto and 'MORAL' in texto:
        return 'ambos'
    if 'FISICA' in texto:
        return 'fisica'
    if 'MORAL' in texto:
        return 'moral'
    return 'ambos'

def mapear_etapa_empresa(texto):
    texto = str(texto).upper()
    mapa = {
        'OPERACIÓN': 'operacion',
        'OPERACION': 'operacion',
        'CONSTITUCIÓN': 'constitucion',
        'CONSTITUCION': 'constitucion',
        'EXPANSIÓN': 'expansion',
        'EXPANSION': 'expansion',
        'NINGUNA': 'ninguna',
        'IDEA': 'idea',
    }
    for key, value in mapa.items():
        if key in texto:
            return value
    return 'cualquier'

def main():
    print("="*70)
    print("🚀 IMPORTANDO TRÁMITES ESTATALES DESDE EXCEL")
    print("="*70)

    ruta = r"C:\Users\DDEM03\Downloads\16165.xlsx"
    
    if not os.path.exists(ruta):
        print(f"❌ Archivo no encontrado: {ruta}")
        return

    try:
        df = pd.read_excel(ruta)
        print(f"📊 {len(df)} registros encontrados")
        print(f"📋 Columnas disponibles: {list(df.columns)}")
    except Exception as e:
        print(f"❌ Error al leer: {e}")
        return

    contador = 0
    creados = 0
    actualizados = 0
    errores = []

    for i, row in df.iterrows():
        try:
            homoclave = limpiar(row.get('TraHomoclave', ''))
            if not homoclave:
                homoclave = f"TMP-{i:04d}"
            
            nombre = limpiar(row.get('TraNombre', ''))
            if not nombre:
                nombre = f"Trámite {i+1}"

            dependencia = limpiar(row.get('DepNombre', ''))
            unidad = limpiar(row.get('UniNombre', ''))
            siglas = limpiar(row.get('DepSiglas', ''))
            entidad = limpiar(row.get('Entidad', 'Tabasco'))
            municipio = limpiar(row.get('Municipio', ''))
            if municipio == 'No aplica':
                municipio = ''

            # Nivel de gobierno
            nivel_gobierno = mapear_nivel_gobierno(dependencia)

            # Tipo de trámite
            tipo_tramite = mapear_tipo_tramite(row.get('TipoTramite', ''))

            # Descripción
            descripcion = limpiar(row.get('TraDescripcionCiudadana', ''))
            if not descripcion:
                descripcion = nombre

            # Costo
            tiene_costo = limpiar_booleano(row.get('TraCosto', False))
            monto_fijo = limpiar_booleano(row.get('MontoFijo', False))
            monto = limpiar_numero(row.get('Monto', None))
            rango_inicial = limpiar_numero(row.get('RangoMontoInicial', None))
            rango_final = limpiar_numero(row.get('RangoMontoFinal', None))
            moneda = limpiar(row.get('TipoMoneda', 'MXN'))
            if moneda and 'UMA' in moneda:
                moneda = 'UMA'
            metodo_calculo = limpiar(row.get('MontoMetodo', ''))
            momento_pago = limpiar(row.get('MontoMomentoRealizaPago', ''))
            
            # Pagos
            pago_oficinas = limpiar_booleano(row.get('MontoOficinas', False))
            pago_banco = limpiar_booleano(row.get('MontoBanco', False))
            pago_en_linea = limpiar_booleano(row.get('MontoEnLinea', False))
            pago_tiendas = limpiar_booleano(row.get('MontoTiendas', False))
            otros_pagos = limpiar(row.get('MontosOtros', ''))

            # Canales
            canales = limpiar(row.get('CanalesAtencion', ''))
            es_presencial = 'PRESENCIAL' in canales.upper() or 'Presencial' in canales
            es_en_linea = 'Electrónico' in canales or 'En línea' in canales or 'Medios electrónicos' in canales

            # Capacidades digitales
            permite_cita = limpiar_booleano(row.get('PermiteAgendarCita', False))
            cita_linea = limpiar_booleano(row.get('AgendarCitaEnLinea', False))
            descarga_formatos = limpiar_booleano(row.get('DescargaFormatos', False))
            llenar_linea = limpiar_booleano(row.get('LlenarLinea', False))
            enviar_formatos = limpiar_booleano(row.get('EnviarFormatos', False))
            existe_app = limpiar_booleano(row.get('ExisteAppTramite', False))
            existe_web = limpiar_booleano(row.get('ExisteWebTramite', False))
            completo_linea = limpiar_booleano(row.get('CompletamenteLinea', False))
            cargar_docs = limpiar_booleano(row.get('CargarDocumentos', False))
            seguimiento_linea = limpiar_booleano(row.get('DarSeguimientoLinea', False))
            enviar_recibir = limpiar_booleano(row.get('EnviarRecibirInfo', False))
            resolucion_internet = limpiar_booleano(row.get('ResolucionInternet', False))
            firma_electronica = limpiar_booleano(row.get('FirmaElectronica', False))
            notif_linea = limpiar_booleano(row.get('NotificacionesLinea', False))
            notif_plazo_prevencion = limpiar_booleano(row.get('NotificacionesPlazoPrevencion', False))
            notif_plazo_respuesta = limpiar_booleano(row.get('NotificacionesPlazoRespuesta', False))
            resolucion_inmediata = limpiar_booleano(row.get('ResolucionInmediata', False))

            # Tiempos
            plazo_maximo = limpiar(row.get('PlazoMaximo', ''))
            plazo_prevencion = limpiar(row.get('PlazoPrevencion', ''))
            plazo_para_prevenir = limpiar(row.get('PlazoPprevenir', ''))
            vigencia = limpiar(row.get('Vigencia', 'Indefinido'))
            
            # Requisitos
            requisitos_texto = limpiar(row.get('ListRequisitos', ''))
            num_requisitos = limpiar_numero(row.get('NumRequisitos', 0))
            if num_requisitos is None:
                num_requisitos = 0
            num_requisitos = int(num_requisitos)
            
            num_formatos = limpiar_numero(row.get('NumFormatos', 0))
            if num_formatos is None:
                num_formatos = 0
            num_formatos = int(num_formatos)

            # Extraer requisitos como lista
            requisitos_lista = []
            if requisitos_texto:
                if '|' in requisitos_texto:
                    requisitos_lista = [r.strip() for r in requisitos_texto.split('|') if r.strip()]
                else:
                    requisitos_lista = [r.strip() for r in requisitos_texto.split('\n') if r.strip()]

            # Tipo de persona
            tipo_persona = mapear_tipo_persona(row.get('TraPersona', ''))

            # Quién solicita
            quien_solicita = limpiar(row.get('QuienSolicita', ''))

            # Etapa de empresa
            etapa_empresa = mapear_etapa_empresa(row.get('EtapaEmpresa', ''))

            # Estadísticas
            resoluciones_favorables = limpiar_numero(row.get('TraResolucionesFavorables', 0))
            if resoluciones_favorables is None:
                resoluciones_favorables = 0
            resoluciones_favorables = int(resoluciones_favorables)
            
            resoluciones_negativas = limpiar_numero(row.get('TraResolucionesNegativas', 0))
            if resoluciones_negativas is None:
                resoluciones_negativas = 0
            resoluciones_negativas = int(resoluciones_negativas)

            # Tipo ficta
            tipo_ficta = limpiar(row.get('TipoFicta', ''))

            # Frecuencia anual
            frecuencia_anual = limpiar_numero(row.get('FrecAnual', None))
            if frecuencia_anual is not None:
                frecuencia_anual = int(frecuencia_anual)

            # Fechas
            fecha_modificacion = row.get('TraFechaModificacion', None)
            if pd.notna(fecha_modificacion) and fecha_modificacion:
                try:
                    fecha_modificacion = pd.to_datetime(fecha_modificacion).date()
                except:
                    fecha_modificacion = None
            else:
                fecha_modificacion = None

            fecha_corte = row.get('FechaCorte', None)
            if pd.notna(fecha_corte) and fecha_corte:
                try:
                    fecha_corte = pd.to_datetime(fecha_corte).date()
                except:
                    fecha_corte = None
            else:
                fecha_corte = None

            # Sector
            sector = limpiar(row.get('Sector', ''))
            sub_sector = limpiar(row.get('SubSector', ''))

            # URLs
            url = limpiar(row.get('CnUrl', ''))
            liga_descarga = limpiar(row.get('LigaDescarga', ''))

            # Inspecciones
            requiere_inspeccion = limpiar_booleano(row.get('TramiteRequiereInspeccion', False))
            objetivo_inspeccion = limpiar(row.get('ObjetivoInspeccion', ''))
            homoclave_inspeccion = limpiar(row.get('HomoclaveInspeccion', ''))
            descripcion_inspeccion = limpiar(row.get('CriDescripcion', ''))

            # Fundamentos jurídicos
            fundamentos = limpiar(row.get('FundamentosJuridicos', ''))

            # Palabras clave
            palabras_clave = limpiar(row.get('TraNombre', ''))
            palabras = re.sub(r'[^\w\s]', ' ', palabras_clave)
            palabras_clave = ' '.join(palabras.split()[:8])

            # ============================================================
            # CREAR O ACTUALIZAR
            # ============================================================
            defaults = {
                'nombre': nombre[:500],
                'descripcion': descripcion[:2000],
                'descripcion_ciudadana': descripcion[:2000],
                'nivel_gobierno': nivel_gobierno,
                'entidad': entidad[:100] if entidad else 'Tabasco',
                'municipio': municipio[:100] if municipio else '',
                'dependencia': dependencia[:300] if dependencia else 'No especificada',
                'unidad_administrativa': unidad[:300] if unidad else '',
                'siglas_dependencia': siglas[:50] if siglas else '',
                
                'tipo_sujeto': 'estatal',
                'tipo_tramite': tipo_tramite,
                'tipo_persona': tipo_persona,
                'quien_solicita': quien_solicita[:200],
                'etapa_empresa': etapa_empresa,
                
                'tiene_costo': tiene_costo,
                'costo_promedio': monto,
                'moneda': moneda[:20] if moneda else 'MXN',
                'descripcion_costo': metodo_calculo[:500],
                'monto_fijo': monto_fijo,
                'rango_monto_inicial': rango_inicial,
                'rango_monto_final': rango_final,
                'metodo_calculo_monto': metodo_calculo[:500],
                'momento_pago': momento_pago[:200],
                'pago_oficinas': pago_oficinas,
                'pago_banco': pago_banco,
                'pago_en_linea': pago_en_linea,
                'pago_tiendas': pago_tiendas,
                'otros_metodos_pago': otros_pagos[:500],
                
                'tiempo_promedio_resolucion': plazo_maximo[:100],
                'vigencia': vigencia[:100] if vigencia else 'Indefinido',
                'plazo_prevencion': plazo_prevencion[:100],
                'plazo_para_prevenir': plazo_para_prevenir[:100],
                'plazo_maximo': plazo_maximo[:100],
                
                'canales_atencion': canales[:200],
                'es_en_linea': es_en_linea,
                'url_tramite': url[:500],
                'es_presencial': es_presencial,
                'porcentaje_digital': 100 if completo_linea else 80 if es_en_linea else 20,
                
                'permite_agendar_cita': permite_cita,
                'agendar_cita_en_linea': cita_linea,
                'descarga_formatos': descarga_formatos,
                'llenar_en_linea': llenar_linea,
                'enviar_formatos': enviar_formatos,
                'existe_app': existe_app,
                'existe_web': existe_web,
                'completamente_en_linea': completo_linea,
                'cargar_documentos': cargar_docs,
                'dar_seguimiento_linea': seguimiento_linea,
                'enviar_recibir_info': enviar_recibir,
                'resolucion_internet': resolucion_internet,
                'firma_electronica': firma_electronica,
                'notificaciones_linea': notif_linea,
                'notificaciones_plazo_prevencion': notif_plazo_prevencion,
                'notificaciones_plazo_respuesta': notif_plazo_respuesta,
                'resolucion_inmediata': resolucion_inmediata,
                
                'liga_descarga': liga_descarga[:500] if liga_descarga else '',
                
                'requisitos_documentacion': requisitos_lista,
                'num_requisitos': num_requisitos,
                'requisitos_texto': requisitos_texto[:2000],
                'num_formatos': num_formatos,
                
                'requiere_inspeccion': requiere_inspeccion,
                'objetivo_inspeccion': objetivo_inspeccion[:500],
                'homoclave_inspeccion': homoclave_inspeccion[:100],
                'descripcion_inspeccion': descripcion_inspeccion[:500],
                
                'fundamentos_juridicos': fundamentos[:2000],
                
                'frecuencia_anual': frecuencia_anual,
                'resoluciones_favorables': resoluciones_favorables,
                'resoluciones_negativas': resoluciones_negativas,
                'tipo_ficta': tipo_ficta[:50],
                'fecha_corte': fecha_corte,
                'fecha_modificacion': fecha_modificacion,
                
                'sector': sector[:200],
                'sub_sector': sub_sector[:200],
                
                'palabras_clave': palabras_clave[:500],
                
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
            print(f"{estado} [{contador}] {tramite.homoclave[:20]} - {tramite.nombre[:40]} ({tramite.nivel_gobierno})")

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

    if errores:
        print("\n⚠️ ÚLTIMOS ERRORES:")
        for e in errores[-5:]:
            print(f"  - {e}")

    print("\n📊 TRÁMITES POR NIVEL DE GOBIERNO:")
    niveles = Tramite.objects.values('nivel_gobierno').annotate(total=Count('id'))
    for n in niveles:
        nombre = {
            'federal': '🇲🇽 Federal',
            'estatal': '🏛️ Estatal',
            'municipal': '🏙️ Municipal'
        }.get(n['nivel_gobierno'], n['nivel_gobierno'])
        print(f"  - {nombre}: {n['total']}")

    print(f"\n🎉 Total trámites en el sistema: {Tramite.objects.count()}")
    print("="*70)

if __name__ == "__main__":
    main()