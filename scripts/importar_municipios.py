#!/usr/bin/env python
import os
import sys
import pandas as pd
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.municipios.models import Municipio

def limpiar(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return ''
    return str(texto).strip()

def limpiar_numero(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return None
    texto = str(texto).replace(',', '').replace(' km²', '').replace(' hab', '').replace(' habitantes', '')
    numeros = re.findall(r'[\d.]+', texto)
    if numeros:
        try:
            return float(numeros[0])
        except:
            return None
    return None

def mapear_booleano(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return False
    texto = str(texto).upper()
    valores_si = ['SI', 'SÍ', 'YES', 'VERDADERO', 'TRUE', 'X', 'PRESENTE', 'ALTA', 'MUY ALTA', 'SÍ,']
    for v in valores_si:
        if v in texto:
            return True
    return False

def extraer_distancia(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return None
    texto = str(texto)
    numeros = re.findall(r'[\d,]+', texto)
    if numeros:
        try:
            return int(numeros[0].replace(',', ''))
        except:
            return None
    return None

def extraer_ranking(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return None
    texto = str(texto)
    numeros = re.findall(r'#(\d+)', texto)
    if numeros:
        try:
            return int(numeros[0])
        except:
            return None
    # Si no encuentra con #, buscar "1 de 17"
    numeros2 = re.findall(r'(\d+) de 17', texto)
    if numeros2:
        try:
            return int(numeros2[0])
        except:
            return None
    return None

def mapear_conectividad(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return 'MEDIA'
    texto = str(texto).upper()
    if 'ALTA' in texto:
        return 'ALTA'
    elif 'MEDIA' in texto:
        return 'MEDIA'
    elif 'BAJA' in texto:
        return 'BAJA'
    return 'MEDIA'

def main():
    print("="*60)
    print("🚀 IMPORTANDO DATOS DE MUNICIPIOS (FINAL)")
    print("="*60)
    
    ruta = r"C:\Users\DDEM03\Downloads\muni.xlsx"
    
    if not os.path.exists(ruta):
        print(f"❌ Archivo no encontrado: {ruta}")
        return
    
    xl = pd.ExcelFile(ruta)
    
    nombre_map = {
        'villahermosa': 'Villahermosa',
        'cardenas': 'Cardenas',
        'paraiso': 'Paraiso',
        'comalcalco': 'Comalcalco',
        'huimanguillo': 'Huimanguillo',
        'Macuspana': 'Macuspana',
        'Jalpa de Méndez': 'Jalpa De Méndez',
        'Nacajuca': 'Nacajuca',
        'Cunduacán': 'Cunduacán',
        'Centla': 'Centla',
        'Tenosique': 'Tenosique',
        'Balancán': 'Balancán',
        'Teapa': 'Teapa',
        'Emiliano Zapata': 'Emiliano Zapata',
        'Jalapa': 'Jalapa',
        'Tacotalpa': 'Tacotalpa',
        'Jonuta': 'Jonuta'
    }
    
    for sheet_name, municipio_nombre in nombre_map.items():
        if sheet_name not in xl.sheet_names:
            print(f"⚠️ Hoja {sheet_name} no encontrada")
            continue
        
        print(f"\n📊 Procesando: {sheet_name}")
        
        try:
            df = pd.read_excel(ruta, sheet_name=sheet_name)
            print(f"   ✅ {len(df)} registros")
            
            data = {}
            
            for _, row in df.iterrows():
                indicador = limpiar(row.get('Indicador', ''))
                valor = limpiar(row.get('Valor', ''))
                
                if not indicador or not valor:
                    continue
                
                # ========== DATOS GENERALES ==========
                if 'Cabecera municipal' in indicador:
                    data['cabecera_municipal'] = valor
                elif 'Superficie' in indicador:
                    data['superficie_km2'] = limpiar_numero(valor)
                elif 'Participación territorial estatal' in indicador:
                    data['participacion_territorial'] = limpiar_numero(valor)
                elif 'Localidades' in indicador or 'Número de localidades' in indicador:
                    data['numero_localidades'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                
                # ========== POBLACIÓN ==========
                elif 'Población total' in indicador:
                    data['poblacion'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else 0
                elif 'Ranking estatal por población' in indicador:
                    data['ranking_poblacion'] = extraer_ranking(valor)
                elif 'Densidad poblacional' in indicador:
                    data['densidad_poblacional'] = limpiar_numero(valor)
                elif 'Crecimiento poblacional' in indicador:
                    data['crecimiento_poblacional'] = limpiar_numero(valor)
                elif 'Participación de la población estatal' in indicador:
                    data['participacion_poblacion_estatal'] = limpiar_numero(valor)
                elif 'Viviendas particulares' in indicador:
                    data['viviendas'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'PEA' in indicador:
                    data['pea'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                
                # ========== ECONOMÍA ==========
                elif 'Actividad económica principal' in indicador or 'Actividades principales' in indicador or 'Actividad predominante' in indicador:
                    data['actividad_economica_principal'] = valor
                elif 'Unidades económicas' in indicador:
                    # Extraer número incluso si hay texto
                    num = limpiar_numero(valor)
                    if num:
                        data['unidades_economicas'] = int(num)
                    else:
                        # Intentar extraer con regex
                        nums = re.findall(r'[\d,]+', valor)
                        if nums:
                            try:
                                data['unidades_economicas'] = int(nums[0].replace(',', ''))
                            except:
                                pass
                elif 'Participación estatal de unidades económicas' in indicador:
                    data['participacion_unidades_economicas'] = limpiar_numero(valor)
                
                # ========== CAPITAL HUMANO ==========
                elif 'Universidades' in indicador or 'Instituciones de educación superior' in indicador or 'Universidad pública' in indicador:
                    if 'universidades' not in data:
                        data['universidades'] = []
                    data['universidades'].append(valor)
                elif 'Hospital' in indicador:
                    if 'hospitales' not in data:
                        data['hospitales'] = []
                    data['hospitales'].append(valor)
                
                # ========== INFRAESTRUCTURA ==========
                elif 'Aeropuerto comercial' in indicador:
                    data['aeropuerto_comercial'] = mapear_booleano(valor)
                elif indicador == 'Aeropuerto':
                    data['aeropuerto_nombre'] = valor
                elif 'Pasajeros anuales' in indicador:
                    data['aeropuerto_pasajeros'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'Estación Tren Maya' in indicador:
                    # Si dice "Cercanía al Tren Maya" puede ser "Alta" -> considerarlo como Sí
                    if 'Cercanía' in indicador:
                        data['estacion_tren_maya'] = mapear_booleano(valor)
                    else:
                        data['estacion_tren_maya'] = mapear_booleano(valor)
                elif 'Ferrocarril de carga' in indicador:
                    data['ferrocarril_carga'] = mapear_booleano(valor)
                elif 'Puerto marítimo' in indicador:
                    data['puerto_maritimo'] = mapear_booleano(valor)
                elif 'Puerto Dos Bocas' in indicador:
                    data['puerto_maritimo'] = True
                    data['puerto_nombre'] = 'Dos Bocas'
                elif 'Puerto de Frontera' in indicador:
                    data['puerto_maritimo'] = True
                    if 'puerto_nombre' not in data:
                        data['puerto_nombre'] = []
                    data['puerto_nombre'].append('Frontera')
                elif 'Puerto' in indicador and 'marítimo' not in indicador:
                    if 'puerto_nombre' not in data:
                        data['puerto_nombre'] = []
                    data['puerto_nombre'].append(valor)
                
                # ========== LOGÍSTICA ==========
                elif 'Distancia a Villahermosa' in indicador:
                    data['distancia_villahermosa_km'] = extraer_distancia(valor)
                elif 'Distancia a Dos Bocas' in indicador:
                    data['distancia_dos_bocas_km'] = extraer_distancia(valor)
                elif 'Distancia a Coatzacoalcos' in indicador:
                    data['distancia_coatzacoalcos_km'] = extraer_distancia(valor)
                elif 'Distancia a Palenque' in indicador:
                    data['distancia_palenque_km'] = extraer_distancia(valor)
                elif 'Frontera internacional' in indicador or 'Cruce fronterizo' in indicador:
                    data['frontera_internacional'] = mapear_booleano(valor)
                elif 'Conectividad carretera' in indicador:
                    data['conectividad_carretera'] = mapear_conectividad(valor)
                elif 'Acceso a corredor costero' in indicador:
                    data['conectividad_carretera'] = 'ALTA' if mapear_booleano(valor) else 'MEDIA'
                
                # ========== ENERGÍA ==========
                elif 'Refinería Olmeca' in indicador:
                    data['refinería'] = mapear_booleano(valor)
                    if mapear_booleano(valor):
                        data['refinería_nombre'] = 'Refinería Olmeca'
                elif 'Refinería' in indicador and 'Olmeca' not in indicador:
                    data['refinería'] = mapear_booleano(valor)
                elif 'Distancia a Refinería Olmeca' in indicador:
                    data['distancia_refineria_km'] = extraer_distancia(valor)
                elif 'Producción petrolera' in indicador:
                    data['produccion_petrolera'] = mapear_booleano(valor)
                elif 'Campos petroleros' in indicador:
                    data['campos_petroleros'] = mapear_booleano(valor)
                elif 'Instalaciones PEMEX' in indicador or 'Instalaciones estratégicas de PEMEX' in indicador:
                    data['instalaciones_pemex'] = mapear_booleano(valor)
                elif 'Oficinas corporativas de PEMEX' in indicador:
                    data['oficinas_pemex'] = mapear_booleano(valor)
                elif 'Nodo administrativo energético' in indicador or 'Nodo energético' in indicador:
                    data['nodo_energetico_estatal'] = mapear_booleano(valor)
                elif 'Empresas de servicios petroleros' in indicador:
                    data['empresas_servicios_petroleros'] = mapear_booleano(valor)
                elif 'Participación en cadena petrolera' in indicador:
                    data['empresas_servicios_petroleros'] = mapear_booleano(valor)
                
                # ========== AGRICULTURA ==========
                elif 'Actividad agrícola' in indicador:
                    data['actividad_agricola'] = mapear_booleano(valor)
                elif 'Superficie sembrada' in indicador:
                    data['superficie_sembrada_ha'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'Valor producción agrícola' in indicador:
                    data['valor_produccion_agricola_mxn'] = limpiar_numero(valor)
                elif 'Producción agrícola total' in indicador:
                    data['produccion_agricola_total_ton'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'Producción de' in indicador and 'cultivos' not in indicador:
                    if 'cultivos_principales' not in data:
                        data['cultivos_principales'] = []
                    cultivo = indicador.replace('Producción de ', '')
                    data['cultivos_principales'].append(cultivo)
                elif 'Producto principal' in indicador:
                    if 'cultivos_principales' not in data:
                        data['cultivos_principales'] = []
                    data['cultivos_principales'].append(valor)
                elif 'Principales cultivos identificados' in indicador:
                    if 'cultivos_principales' not in data:
                        data['cultivos_principales'] = []
                    data['cultivos_principales'].append(valor)
                
                # ========== GANADERÍA ==========
                elif 'Vocación ganadera' in indicador:
                    data['actividad_ganadera'] = mapear_booleano(valor)
                elif 'Inventario bovino' in indicador:
                    data['inventario_bovino'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'Producción de carne bovina' in indicador:
                    data['produccion_carne_bovina'] = limpiar_numero(valor)
                elif 'Producción de leche' in indicador:
                    data['produccion_leche'] = limpiar_numero(valor)
                elif 'Inventario porcino' in indicador:
                    data['inventario_porcino'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                elif 'Inventario avícola' in indicador:
                    data['inventario_avicola'] = int(limpiar_numero(valor)) if limpiar_numero(valor) else None
                
                # ========== PESCA ==========
                elif 'Actividad pesquera' in indicador:
                    data['actividad_pesquera'] = mapear_booleano(valor)
                elif 'Producción pesquera' in indicador:
                    data['produccion_pesquera'] = limpiar_numero(valor)
                elif 'Litoral marítimo' in indicador or 'Colindancia con Golfo' in indicador:
                    data['litoral_maritimo'] = mapear_booleano(valor)
                elif 'Ríos principales' in indicador:
                    data['rios_principales'] = valor
                elif 'Lagunas' in indicador:
                    data['lagunas'] = valor
                
                # ========== TURISMO ==========
                elif 'Principal atractivo' in indicador:
                    data['atractivos_turisticos'] = valor
                elif 'Playas' in indicador:
                    if 'atractivos_turisticos' not in data:
                        data['atractivos_turisticos'] = []
                    data['atractivos_turisticos'].append(f"Playas: {valor}")
                elif 'Turismo de naturaleza' in indicador or 'Ecoturismo' in indicador:
                    data['turismo_naturaleza'] = mapear_booleano(valor)
                    if 'Ecoturismo' in indicador:
                        data['ecoturismo'] = mapear_booleano(valor)
                elif 'Turismo cultural' in indicador:
                    data['turismo_cultural'] = mapear_booleano(valor)
                elif 'Turismo gastronómico' in indicador:
                    data['turismo_gastronomico'] = mapear_booleano(valor)
                elif 'Zona arqueológica' in indicador:
                    data['zona_arqueologica'] = mapear_booleano(valor)
                elif 'Pueblo Mágico' in indicador:
                    data['pueblo_magico'] = mapear_booleano(valor)
                
                # ========== OPORTUNIDADES ==========
                elif 'Sectores recomendados' in indicador:
                    data['sectores_recomendados'] = valor
                elif 'Proyectos federales' in indicador or 'Proyecto federal' in indicador:
                    if 'proyectos_federales' not in data:
                        data['proyectos_federales'] = []
                    data['proyectos_federales'].append(valor)
                elif 'Potencial exportador' in indicador or 'Conexión al sistema portuario' in indicador:
                    if 'potencial_comercio_exterior' not in data:
                        data['potencial_comercio_exterior'] = []
                    data['potencial_comercio_exterior'].append(valor)
                
                # ========== INCENTIVOS ==========
                elif 'Incentivos' in indicador:
                    data['tiene_incentivos_fiscales'] = mapear_booleano(valor)
                
                # ========== RANKINGS ==========
                elif 'Ranking estatal por superficie' in indicador:
                    data['ranking_superficie'] = extraer_ranking(valor)
                elif 'Ranking estatal agrícola' in indicador:
                    data['ranking_agricola'] = extraer_ranking(valor)
                elif 'Ranking estatal ganadero' in indicador:
                    data['ranking_ganadero'] = extraer_ranking(valor)
                elif 'Ranking estatal petrolero' in indicador:
                    data['ranking_petrolero'] = extraer_ranking(valor)
                elif 'Ranking estatal turístico' in indicador:
                    data['ranking_turistico'] = extraer_ranking(valor)
                elif 'Ranking logístico' in indicador:
                    data['ranking_logistico'] = extraer_ranking(valor)
                elif 'Ranking energético' in indicador:
                    data['ranking_petrolero'] = extraer_ranking(valor)
                elif 'Ranking portuario' in indicador:
                    data['ranking_logistico'] = extraer_ranking(valor)
                elif 'Ranking agrícola' in indicador:
                    data['ranking_agricola'] = extraer_ranking(valor)
            
            # Procesar listas
            for key in ['universidades', 'hospitales', 'proyectos_federales', 'potencial_comercio_exterior']:
                if key in data and isinstance(data[key], list):
                    data[key] = ' | '.join(data[key]) if data[key] else ''
            
            if 'cultivos_principales' in data and isinstance(data['cultivos_principales'], list):
                data['cultivos_principales'] = ' | '.join(data['cultivos_principales']) if data['cultivos_principales'] else ''
            
            if 'atractivos_turisticos' in data and isinstance(data['atractivos_turisticos'], list):
                data['atractivos_turisticos'] = ' | '.join(data['atractivos_turisticos']) if data['atractivos_turisticos'] else ''
            
            if 'puerto_nombre' in data and isinstance(data['puerto_nombre'], list):
                data['puerto_nombre'] = ' | '.join(data['puerto_nombre']) if data['puerto_nombre'] else ''
            
            # Guardar municipio
            municipio, created = Municipio.objects.get_or_create(
                nombre=municipio_nombre,
                defaults={
                    'cabecera_municipal': data.get('cabecera_municipal', ''),
                    'superficie_km2': data.get('superficie_km2'),
                    'participacion_territorial': data.get('participacion_territorial'),
                    'numero_localidades': data.get('numero_localidades'),
                    'poblacion': data.get('poblacion', 0),
                    'ranking_poblacion': data.get('ranking_poblacion'),
                    'densidad_poblacional': data.get('densidad_poblacional'),
                    'crecimiento_poblacional': data.get('crecimiento_poblacional'),
                    'participacion_poblacion_estatal': data.get('participacion_poblacion_estatal'),
                    'viviendas': data.get('viviendas'),
                    'pea': data.get('pea'),
                    'actividad_economica_principal': data.get('actividad_economica_principal', ''),
                    'unidades_economicas': data.get('unidades_economicas'),
                    'participacion_unidades_economicas': data.get('participacion_unidades_economicas'),
                    'universidades': data.get('universidades', ''),
                    'hospitales': data.get('hospitales', ''),
                    'aeropuerto_comercial': data.get('aeropuerto_comercial', False),
                    'aeropuerto_nombre': data.get('aeropuerto_nombre', ''),
                    'aeropuerto_pasajeros': data.get('aeropuerto_pasajeros'),
                    'estacion_tren_maya': data.get('estacion_tren_maya', False),
                    'ferrocarril_carga': data.get('ferrocarril_carga', False),
                    'puerto_maritimo': data.get('puerto_maritimo', False),
                    'puerto_nombre': data.get('puerto_nombre', ''),
                    'distancia_villahermosa_km': data.get('distancia_villahermosa_km'),
                    'distancia_dos_bocas_km': data.get('distancia_dos_bocas_km'),
                    'distancia_coatzacoalcos_km': data.get('distancia_coatzacoalcos_km'),
                    'distancia_palenque_km': data.get('distancia_palenque_km'),
                    'frontera_internacional': data.get('frontera_internacional', False),
                    'conectividad_carretera': data.get('conectividad_carretera', 'MEDIA'),
                    'refinería': data.get('refinería', False),
                    'refinería_nombre': data.get('refinería_nombre', ''),
                    'distancia_refineria_km': data.get('distancia_refineria_km'),
                    'produccion_petrolera': data.get('produccion_petrolera', False),
                    'campos_petroleros': data.get('campos_petroleros', False),
                    'instalaciones_pemex': data.get('instalaciones_pemex', False),
                    'oficinas_pemex': data.get('oficinas_pemex', False),
                    'nodo_energetico_estatal': data.get('nodo_energetico_estatal', False),
                    'empresas_servicios_petroleros': data.get('empresas_servicios_petroleros', False),
                    'actividad_agricola': data.get('actividad_agricola', False),
                    'superficie_sembrada_ha': data.get('superficie_sembrada_ha'),
                    'valor_produccion_agricola_mxn': data.get('valor_produccion_agricola_mxn'),
                    'produccion_agricola_total_ton': data.get('produccion_agricola_total_ton'),
                    'cultivos_principales': data.get('cultivos_principales', ''),
                    'actividad_ganadera': data.get('actividad_ganadera', False),
                    'inventario_bovino': data.get('inventario_bovino'),
                    'produccion_carne_bovina': data.get('produccion_carne_bovina'),
                    'produccion_leche': data.get('produccion_leche'),
                    'inventario_porcino': data.get('inventario_porcino'),
                    'inventario_avicola': data.get('inventario_avicola'),
                    'actividad_pesquera': data.get('actividad_pesquera', False),
                    'produccion_pesquera': data.get('produccion_pesquera'),
                    'litoral_maritimo': data.get('litoral_maritimo', False),
                    'rios_principales': data.get('rios_principales', ''),
                    'lagunas': data.get('lagunas', ''),
                    'atractivos_turisticos': data.get('atractivos_turisticos', ''),
                    'turismo_naturaleza': data.get('turismo_naturaleza', False),
                    'turismo_cultural': data.get('turismo_cultural', False),
                    'turismo_gastronomico': data.get('turismo_gastronomico', False),
                    'zona_arqueologica': data.get('zona_arqueologica', False),
                    'pueblo_magico': data.get('pueblo_magico', False),
                    'ecoturismo': data.get('ecoturismo', False),
                    'ranking_superficie': data.get('ranking_superficie'),
                    'ranking_agricola': data.get('ranking_agricola'),
                    'ranking_ganadero': data.get('ranking_ganadero'),
                    'ranking_petrolero': data.get('ranking_petrolero'),
                    'ranking_turistico': data.get('ranking_turistico'),
                    'ranking_logistico': data.get('ranking_logistico'),
                    'sectores_recomendados': data.get('sectores_recomendados', ''),
                    'proyectos_federales': data.get('proyectos_federales', ''),
                    'potencial_comercio_exterior': data.get('potencial_comercio_exterior', ''),
                    'tiene_incentivos_fiscales': data.get('tiene_incentivos_fiscales', False),
                    'fuente_datos': 'INEGI, SIAP, CONAPESCA, SENER, SICT, PEMEX, CONAGUA, INAH, SADER, Gobierno de Tabasco',
                }
            )
            
            if not created:
                for key, value in data.items():
                    if key != 'nombre' and value is not None and value != '':
                        setattr(municipio, key, value)
                municipio.save()
            
            estado = "🆕 CREADO" if created else "🔄 ACTUALIZADO"
            print(f"   {estado}: {municipio.nombre}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    main()