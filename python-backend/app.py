from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
from sklearn.neighbors import NearestNeighbors
import json
import traceback
import requests
import os

# Importar módulo de análisis inteligente
from smart_analysis import (
    suggest_variables,
    auto_name_clusters,
    generate_insights,
    quick_analysis_config,
    analyze_data_quality,
    validate_before_analysis
)

app = Flask(__name__)

# Configure CORS for production
frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:4321')
CORS(app, resources={r"/*": {"origins": [frontend_url, "http://localhost:4321"]}})

def find_optimal_k_kmeans(X_scaled, max_k=10):
    """
    Encuentra el número óptimo de clusters usando el método del codo (Elbow Method)
    y el Silhouette Score
    """
    n_samples = len(X_scaled)
    max_k = min(max_k, n_samples - 1)  # No puede haber más clusters que muestras - 1
    
    if max_k < 2:
        return 2
    
    inertias = []
    silhouette_scores = []
    k_range = range(2, min(max_k + 1, n_samples))
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        inertias.append(kmeans.inertia_)
        
        # Calcular silhouette score
        if k < n_samples:
            silhouette_scores.append(silhouette_score(X_scaled, labels))
    
    # Encontrar el "codo" usando la segunda derivada
    if len(inertias) >= 3:
        # Calcular la segunda derivada
        differences = np.diff(inertias)
        second_diff = np.diff(differences)
        
        # El codo está donde la segunda derivada es máxima
        optimal_idx = np.argmax(second_diff) + 1  # +1 porque perdemos 1 índice en cada diff
        optimal_k = list(k_range)[optimal_idx]
    else:
        optimal_k = 3  # Default si no hay suficientes datos
    
    # Validar con silhouette score (buscar el máximo en un rango cerca del codo)
    if len(silhouette_scores) > 0:
        # Buscar el mejor silhouette score en ±1 del codo
        search_range = range(max(0, optimal_idx - 1), min(optimal_idx + 2, len(silhouette_scores)))
        best_silhouette_idx = max(search_range, key=lambda i: silhouette_scores[i])
        optimal_k = list(k_range)[best_silhouette_idx]
    
    print(f"Modo automático K-Means: k óptimo = {optimal_k}")
    return optimal_k

def find_optimal_eps_dbscan(X_scaled, min_samples=5):
    """
    Encuentra el epsilon óptimo para DBSCAN usando k-nearest neighbors
    """
    n_samples = len(X_scaled)
    
    # Ajustar min_samples si es necesario
    min_samples = min(min_samples, max(2, n_samples // 10))
    
    # Calcular k-nearest neighbors
    neighbors = NearestNeighbors(n_neighbors=min_samples)
    neighbors_fit = neighbors.fit(X_scaled)
    distances, indices = neighbors_fit.kneighbors(X_scaled)
    
    # Ordenar las distancias del k-ésimo vecino más cercano
    distances = np.sort(distances[:, -1], axis=0)
    
    # Encontrar el "codo" en las distancias
    # Usar el percentil 90 como heurística
    optimal_eps = float(np.percentile(distances, 90))
    
    # Asegurar que eps esté en un rango razonable
    optimal_eps = max(0.1, min(optimal_eps, 2.0))
    
    print(f"Modo automático DBSCAN: eps óptimo = {optimal_eps}, min_samples = {min_samples}")
    return optimal_eps, min_samples

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Python backend is running'
    })

@app.route('/suggest-variables', methods=['POST'])
def suggest_vars():
    """
    TAREA 1.3: Sugerencia inteligente de variables
    Analiza el dataset y sugiere las mejores variables para clustering
    """
    try:
        data = request.json
        dataset = data['dataset']
        columns = data['columns']
        max_vars = data.get('maxVars', 5)
        
        # Obtener sugerencias
        suggestions = suggest_variables(dataset, columns, max_vars)
        
        return jsonify({
            'success': True,
            'suggestions': suggestions
        })
        
    except Exception as e:
        print("Error en suggest-variables:")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/quick-start', methods=['POST'])
def quick_start():
    """
    TAREA 2.2: Configuración automática para Quick Start
    Genera configuración óptima para análisis rápido
    """
    try:
        data = request.json
        dataset = data['dataset']
        columns = data['columns']
        
        # Generar configuración automática
        config = quick_analysis_config(dataset, columns)
        
        return jsonify({
            'success': True,
            'config': config
        })
        
    except Exception as e:
        print("Error en quick-start:")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/data-quality', methods=['POST'])
def data_quality():
    """
    TAREA 1.1: Pre-análisis de Calidad de Datos
    Analiza la calidad del dataset antes del clustering
    """
    try:
        data = request.json
        dataset = data['dataset']
        columns = data['columns']
        
        # Analizar calidad
        quality_report = analyze_data_quality(dataset, columns)
        
        return jsonify({
            'success': True,
            'quality': quality_report
        })
        
    except Exception as e:
        print("Error en data-quality:")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/validate', methods=['POST'])
def validate():
    """
    TAREA 2.3: Validación Preventiva
    Valida el dataset antes de ejecutar el análisis
    """
    try:
        data = request.json
        dataset = data['dataset']
        columns = data['columns']
        selected_columns = data.get('selectedColumns', None)
        
        # Validar
        validation = validate_before_analysis(dataset, columns, selected_columns)
        
        return jsonify({
            'success': True,
            'validation': validation
        })
        
    except Exception as e:
        print("Error en validate:")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    """Main clustering analysis endpoint"""
    try:
        print("=" * 50)
        print("Solicitud de análisis recibida")
        print("=" * 50)
        
        data = request.json
        if not data:
            raise ValueError("No se recibieron datos en la solicitud")
        
        dataset = data.get('dataset')
        algorithm = data.get('algorithm')
        config = data.get('config')
        
        if not dataset or not algorithm or not config:
            raise ValueError("Faltan parámetros requeridos: dataset, algorithm o config")
        
        print(f"Algoritmo: {algorithm}")
        print(f"Tamaño del dataset: {len(dataset)} filas")
        
        # Crear DataFrame
        df = pd.DataFrame(dataset)
        
        if df.empty:
            raise ValueError("El dataset está vacío")
        
        # Validar que las columnas seleccionadas existan
        selected_columns = config.get('selectedColumns', [])
        if not selected_columns:
            raise ValueError("No se especificaron columnas para el análisis")
        
        missing_columns = [col for col in selected_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Columnas no encontradas: {missing_columns}")
        
        print(f"Columnas seleccionadas: {selected_columns}")
        
        # Seleccionar columnas especificadas
        X = df[selected_columns].copy()
        
        # Validar que haya al menos 2 filas
        if len(X) < 2:
            raise ValueError("Se necesitan al menos 2 filas de datos para el clustering")
        
        # Manejar valores faltantes - solo en columnas numéricas
        for col in X.columns:
            if X[col].isna().all():
                raise ValueError(f"La columna '{col}' está completamente vacía (todos los valores son NaN)")
            # Llenar NaN con la media, pero solo si hay valores válidos
            if X[col].dtype in ['int64', 'float64']:
                mean_val = X[col].mean()
                if pd.isna(mean_val):
                    # Si la media también es NaN, usar 0
                    X[col] = X[col].fillna(0)
                else:
                    X[col] = X[col].fillna(mean_val)
            else:
                # Para columnas no numéricas, intentar convertir o eliminar
                X[col] = pd.to_numeric(X[col], errors='coerce').fillna(0)
        
        print(f"Datos procesados: {X.shape[0]} filas, {X.shape[1]} columnas")
        
        # Escalar datos
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        results = {}
        auto_mode = config.get('autoMode', False)
        
        # Aplicar clustering según algoritmo
        if algorithm == 'kmeans':
            # Determinar número de clusters
            if auto_mode:
                n_clusters = find_optimal_k_kmeans(X_scaled, max_k=10)
                results['auto_params'] = {
                    'n_clusters': n_clusters,
                    'method': 'Elbow Method + Silhouette Score'
                }
            else:
                n_clusters = config.get('nClusters', 3)
                if not isinstance(n_clusters, int) or n_clusters < 2:
                    raise ValueError("nClusters debe ser un entero >= 2")
            
            model = KMeans(
                n_clusters=n_clusters,
                random_state=42,
                n_init=10
            )
            labels = model.fit_predict(X_scaled)
            
            # Calcular métricas
            silhouette = silhouette_score(X_scaled, labels)
            davies_bouldin = davies_bouldin_score(X_scaled, labels)
            calinski = calinski_harabasz_score(X_scaled, labels)
            
            # Preparar resultados
            results = {
                'labels': labels.tolist(),
                'centers': model.cluster_centers_.tolist(),
                'inertia': float(model.inertia_),
                'n_clusters': n_clusters,
                'metrics': {
                    'silhouette_score': float(silhouette),
                    'davies_bouldin_score': float(davies_bouldin),
                    'calinski_harabasz_score': float(calinski)
                }
            }
            
        elif algorithm == 'dbscan':
            # Determinar parámetros
            if auto_mode:
                eps, min_samples = find_optimal_eps_dbscan(X_scaled)
                results['auto_params'] = {
                    'eps': eps,
                    'min_samples': min_samples,
                    'method': 'k-Nearest Neighbors'
                }
            else:
                eps = config.get('eps', 0.5)
                min_samples = config.get('minSamples', 5)
            
            model = DBSCAN(
                eps=eps,
                min_samples=min_samples
            )
            labels = model.fit_predict(X_scaled)
            
            # Calcular número de clusters (excluyendo ruido -1)
            n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
            n_noise = list(labels).count(-1)
            
            results = {
                'labels': labels.tolist(),
                'n_clusters': n_clusters,
                'n_noise': n_noise,
                'metrics': {}
            }
            
            # Calcular métricas solo si hay más de 1 cluster
            if n_clusters > 1:
                # Filtrar puntos de ruido para métricas
                mask = labels != -1
                if mask.sum() > 0:
                    X_filtered = X_scaled[mask]
                    labels_filtered = labels[mask]
                    
                    silhouette = silhouette_score(X_filtered, labels_filtered)
                    davies_bouldin = davies_bouldin_score(X_filtered, labels_filtered)
                    calinski = calinski_harabasz_score(X_filtered, labels_filtered)
                    
                    results['metrics'] = {
                        'silhouette_score': float(silhouette),
                        'davies_bouldin_score': float(davies_bouldin),
                        'calinski_harabasz_score': float(calinski)
                    }
        
        # Agregar estadísticas por cluster
        cluster_stats = []
        unique_labels = sorted(set(labels))
        
        for label in unique_labels:
            mask = labels == label
            cluster_data = X[mask]
            
            stats = {
                'label': int(label),
                'size': int(mask.sum()),
                'percentage': float((mask.sum() / len(labels)) * 100)
            }
            
            if label != -1:  # No calcular stats para ruido en DBSCAN
                for col in selected_columns:
                    mean_val = cluster_data[col].mean()
                    std_val = cluster_data[col].std()
                    stats[f'{col}_mean'] = float(mean_val) if not pd.isna(mean_val) else 0.0
                    stats[f'{col}_std'] = float(std_val) if not pd.isna(std_val) else 0.0
            
            cluster_stats.append(stats)
        
        results['cluster_stats'] = cluster_stats
        
        # Agregar dataset completo con labels para visualizaciones
        results['data_with_clusters'] = {
            'data': X.values.tolist(),  # Datos originales (no escalados)
            'labels': labels.tolist(),
            'columns': selected_columns
        }
        
        # TAREA 3.1: Nomenclatura automática de clusters
        cluster_names = auto_name_clusters(cluster_stats, selected_columns)
        results['cluster_names'] = cluster_names
        
        # TAREA 3.2: Generación de insights automáticos
        insights = generate_insights(
            cluster_stats, 
            selected_columns, 
            results.get('metrics', {}),
            algorithm
        )
        results['insights'] = insights
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        print("Error en análisis:")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/recommendations', methods=['POST'])
def get_recommendations():
    """
    TAREA: Sistema de Recomendaciones con IA (Groq API)
    Genera recomendaciones de marketing y operaciones basadas en los resultados de clustering
    """
    try:
        print("=" * 50)
        print("Solicitud de recomendaciones recibida")
        print("=" * 50)
        
        data = request.json
        if not data:
            print("ERROR: No se recibieron datos en la solicitud")
            return jsonify({
                'success': False,
                'error': 'No se recibieron datos en la solicitud'
            }), 400
        
        cluster_stats = data.get('clusterStats', [])
        variables = data.get('variables', [])
        algorithm = data.get('algorithm', 'kmeans')
        metrics = data.get('metrics', {})
        dataset_info = data.get('datasetInfo', {})
        cluster_names = data.get('clusterNames', [])  # Nombres monetarios de clusters
        
        print(f"Datos recibidos:")
        print(f"  - clusterStats: {len(cluster_stats) if cluster_stats else 0} clusters")
        print(f"  - variables: {variables}")
        print(f"  - algorithm: {algorithm}")
        print(f"  - metrics: {metrics}")
        
        if not cluster_stats:
            print("ERROR: No hay cluster_stats")
            return jsonify({
                'success': False,
                'error': 'Faltan datos de clusters'
            }), 400
        
        if not variables:
            print("ERROR: No hay variables")
            return jsonify({
                'success': False,
                'error': 'Faltan variables para el análisis'
            }), 400
        
        # Preparar contexto para la IA
        valid_clusters = [s for s in cluster_stats if isinstance(s, dict) and s.get('label', -1) != -1]
        n_clusters = len(valid_clusters)
        total_elements = sum(s.get('size', 0) for s in cluster_stats if isinstance(s, dict))
        
        print(f"Clusters válidos: {n_clusters}, Total elementos: {total_elements}")
        
        if n_clusters == 0:
            print("ERROR: No hay clusters válidos")
            return jsonify({
                'success': False,
                'error': 'No se encontraron clusters válidos en los datos'
            }), 400
        
        context = {
            'algorithm': algorithm,
            'n_clusters': n_clusters,
            'total_elements': total_elements,
            'variables': variables,
            'metrics': metrics,
            'clusters': []
        }
        
        # Preparar información de cada cluster
        for stat in cluster_stats:
            if not isinstance(stat, dict):
                print(f"ADVERTENCIA: Cluster stat no es un diccionario: {type(stat)}")
                continue
                
            if stat.get('label', -1) == -1:
                continue  # Saltar ruido
            
            # Buscar nombre monetario del cluster
            cluster_name_info = next((n for n in cluster_names if n.get('cluster') == stat.get('label')), None)
            cluster_display_name = cluster_name_info.get('name', f'Cluster {stat.get("label")}') if cluster_name_info else f'Cluster {stat.get("label")}'
            
            cluster_info = {
                'label': stat.get('label'),
                'name': cluster_display_name,  # Nombre monetario (ej: "Clientes Clase Baja")
                'size': stat.get('size', 0),
                'percentage': stat.get('percentage', 0.0),
                'characteristics': {}
            }
            
            # Agregar características por variable
            for var in variables:
                if not isinstance(var, str):
                    continue
                mean_key = f'{var}_mean'
                std_key = f'{var}_std'
                
                if mean_key in stat:
                    try:
                        mean_val = float(stat[mean_key])
                        std_val = float(stat.get(std_key, 0))
                        cluster_info['characteristics'][var] = {
                            'mean': mean_val,
                            'std': std_val
                        }
                    except (ValueError, TypeError) as e:
                        print(f"ADVERTENCIA: Error al procesar variable {var}: {e}")
                        continue
            
            if cluster_info['characteristics']:  # Solo agregar si tiene características
                context['clusters'].append(cluster_info)
        
        if not context['clusters']:
            print("ERROR: No se pudieron procesar clusters con características")
            return jsonify({
                'success': False,
                'error': 'No se pudieron procesar las características de los clusters'
            }), 400
        
        print(f"Contexto preparado: {len(context['clusters'])} clusters con características")
        
        # Crear prompt para Groq API
        try:
            metrics_str = ""
            if metrics:
                metrics_str = f"""
MÉTRICAS DE CALIDAD:
- Silhouette Score: {metrics.get('silhouette_score', 'N/A')}
- Davies-Bouldin Score: {metrics.get('davies_bouldin_score', 'N/A')}
- Calinski-Harabasz Score: {metrics.get('calinski_harabasz_score', 'N/A')}
"""
            
            prompt = f"""Eres un experto en análisis de datos y estrategia de negocio para restaurantes. Analiza los siguientes resultados de clustering y proporciona recomendaciones específicas de marketing y operaciones.

CONTEXTO IMPORTANTE:
Los clusters representan GRUPOS ECONÓMICOS DE CLIENTES DE UN RESTAURANTE. Cada grupo tiene diferentes capacidades de gasto y preferencias. Tus recomendaciones deben ser específicas para la industria de restaurantes.

CONTEXTO DEL ANÁLISIS:
- Algoritmo utilizado: {context['algorithm']}
- Número de grupos económicos: {context['n_clusters']}
- Total de clientes analizados: {context['total_elements']}
- Variables analizadas: {', '.join(context['variables'])}

{metrics_str}
CARACTERÍSTICAS DE CADA GRUPO ECONÓMICO:
"""
            
            for cluster in context['clusters']:
                prompt += f"""
{cluster.get('name', f'GRUPO {cluster["label"]}')}:
- Tamaño: {cluster['size']} clientes ({cluster['percentage']:.1f}% del total)
- Características promedio de gasto:
"""
                for var, stats in cluster['characteristics'].items():
                    prompt += f"  • {var}: ${stats['mean']:.2f} (desv. estándar: ${stats['std']:.2f})\n"
            
            prompt += """
TAREA:
Proporciona recomendaciones específicas y accionables para un RESTAURANTE en formato JSON con la siguiente estructura:
{
  "marketing": {
    "segmentacion": ["recomendación 1", "recomendación 2"],
    "estrategias": ["estrategia 1", "estrategia 2"],
    "mensajeria": ["mensaje para grupo 0", "mensaje para grupo 1"]
  },
  "operaciones": {
    "optimizacion": ["recomendación 1", "recomendación 2"],
    "recursos": ["recomendación 1", "recomendación 2"],
    "procesos": ["recomendación 1", "recomendación 2"]
  },
  "insights": ["insight 1", "insight 2", "insight 3"]
}

IMPORTANTE - RECOMENDACIONES ESPECÍFICAS PARA RESTAURANTE:

Para CLIENTES CLASE BAJA (menor gasto):
- Marketing: Menús económicos, combos familiares, descuentos en días específicos, promociones 2x1
- Operaciones: Optimizar costos, porciones ajustadas, servicio rápido, menú del día
- Fidelización: Tarjetas de puntos, descuentos por frecuencia, cupones

Para CLIENTES CLASE MEDIA (gasto moderado):
- Marketing: Menú variado, promociones especiales, eventos temáticos, programa de lealtad
- Operaciones: Balance calidad-precio, servicio atento, ambiente agradable
- Fidelización: Membresías, descuentos cumpleaños, reservas prioritarias

Para CLIENTES CLASE ALTA (mayor gasto):
- Marketing: Menú premium, platos exclusivos, experiencias gastronómicas, maridajes
- Operaciones: Ingredientes premium, chef especializado, servicio personalizado, ambiente exclusivo
- Fidelización: Eventos VIP, degustaciones privadas, menú personalizado

DIRECTRICES GENERALES:
- Usa los nombres exactos de los grupos (ej: "Clientes Clase Baja", "Clientes Clase Media", "Clientes Clase Alta")
- Menciona los porcentajes de cada grupo para priorizar estrategias
- Enfócate en: precios de menú, tipos de platillos, nivel de servicio, ambiente, programas de lealtad
- Considera el tamaño de cada grupo para asignar recursos
- Sé específico con ejemplos de platillos, precios, promociones
- Proporciona al menos 3 recomendaciones por categoría
- Responde SOLO con el JSON, sin texto adicional
"""
            
            print("Prompt creado, llamando a Groq API...")
            
            # Llamar a Groq API
            groq_api_key = os.getenv('GROQ_API_KEY', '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')
            groq_url = "https://api.groq.com/openai/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {groq_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "llama-3.1-70b-versatile",
                "messages": [
                    {
                        "role": "system",
                        "content": "Eres un experto en análisis de datos y estrategia de negocio. Responde SOLO con JSON válido, sin texto adicional."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            print(f"Enviando solicitud a Groq API...")
            response = requests.post(groq_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                print(f"ERROR en Groq API: {response.status_code}")
                print(f"Respuesta: {response.text[:500]}")
                raise Exception(f'Error al comunicarse con la API de IA: {response.status_code} - {response.text[:200]}')
            
            result = response.json()
            ai_response = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
            if not ai_response:
                print("ADVERTENCIA: Respuesta vacía de Groq API")
                raise Exception('La API de IA no devolvió una respuesta válida')
            
            print(f"Respuesta recibida de Groq API (primeros 200 chars): {ai_response[:200]}")
            
            # Intentar parsear la respuesta JSON
            try:
                # Limpiar la respuesta si tiene markdown
                if '```json' in ai_response:
                    ai_response = ai_response.split('```json')[1].split('```')[0].strip()
                elif '```' in ai_response:
                    ai_response = ai_response.split('```')[1].split('```')[0].strip()
                
                recommendations = json.loads(ai_response)
                print("JSON parseado exitosamente desde Groq API")
            except json.JSONDecodeError as e:
                print(f"ERROR al parsear JSON de IA: {e}")
                print(f"Respuesta completa: {ai_response[:1000]}")
                # Crear respuesta de fallback más detallada
                recommendations = create_fallback_recommendations(context)
                print("Usando recomendaciones de fallback")
        
        except requests.exceptions.RequestException as e:
            print(f"ERROR de red al llamar a Groq API: {e}")
            recommendations = create_fallback_recommendations(context)
            print("Usando recomendaciones de fallback por error de red")
        except Exception as e:
            print(f"ERROR al procesar recomendaciones de IA: {e}")
            recommendations = create_fallback_recommendations(context)
            print("Usando recomendaciones de fallback")
        
        print("Retornando recomendaciones exitosamente")
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
        
    except Exception as e:
        print("=" * 50)
        print("ERROR CRÍTICO en recomendaciones:")
        print(traceback.format_exc())
        print("=" * 50)
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

def create_fallback_recommendations(context):
    """Crea recomendaciones de fallback cuando la IA no está disponible"""
    n_clusters = context['n_clusters']
    variables = context['variables']
    algorithm = context['algorithm']
    
    return {
        "marketing": {
            "segmentacion": [
                f"Segmentar por {n_clusters} grupos identificados usando {algorithm.upper()}",
                f"Personalizar estrategias según características de cada cluster basadas en: {', '.join(variables[:3])}",
                "Crear perfiles de cliente para cada segmento identificado"
            ],
            "estrategias": [
                f"Desarrollar campañas específicas para cada uno de los {n_clusters} segmentos",
                f"Ajustar precios y ofertas según el perfil de cada cluster",
                f"Optimizar canales de comunicación por segmento"
            ],
            "mensajeria": [f"Mensaje personalizado para Cluster {i} basado en sus características únicas" for i in range(n_clusters)]
        },
        "operaciones": {
            "optimizacion": [
                f"Optimizar recursos según tamaño de cada cluster (total: {context['total_elements']} elementos)",
                f"Ajustar procesos operativos por segmento identificado",
                "Implementar automatización para clusters más grandes"
            ],
            "recursos": [
                f"Asignar recursos proporcionales al tamaño de cada cluster",
                f"Priorizar clusters más grandes para maximizar ROI",
                "Balancear atención entre todos los segmentos"
            ],
            "procesos": [
                f"Adaptar procesos según características de cada cluster",
                "Implementar automatización donde sea posible",
                "Crear workflows específicos por segmento"
            ]
        },
        "insights": [
            f"Se identificaron {n_clusters} segmentos distintos usando {algorithm.upper()}",
            f"Cada cluster tiene características únicas basadas en: {', '.join(variables)}",
            f"El análisis incluye {context['total_elements']} elementos totales",
            "Las recomendaciones deben adaptarse al contexto específico del negocio"
        ]
    }

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8000))
    print("=" * 50)
    print("Python Backend para Clustering")
    print(f"Servidor iniciado en: http://0.0.0.0:{port}")
    print("=" * 50)
    app.run(debug=False, port=port, host='0.0.0.0')

