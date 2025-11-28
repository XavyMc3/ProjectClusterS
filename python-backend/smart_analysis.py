"""
Módulo de análisis inteligente para automatización de clustering
Incluye: sugerencia de variables, nomenclatura automática, generación de insights,
pre-análisis de calidad de datos y validación preventiva
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler


def suggest_variables(dataset, columns, max_vars=5):
    """
    Sugiere las mejores variables para clustering basándose en:
    - Varianza (variables con mayor varianza son más informativas)
    - Correlación (evitar variables redundantes)
    
    Args:
        dataset: lista de diccionarios con los datos
        columns: lista de nombres de columnas numéricas
        max_vars: número máximo de variables a sugerir
    
    Returns:
        dict con variables recomendadas, razones y excluidas
    """
    try:
        # Convertir a DataFrame
        df = pd.DataFrame(dataset)
        
        # Seleccionar solo columnas numéricas especificadas
        numeric_data = df[columns].apply(pd.to_numeric, errors='coerce')
        
        # Eliminar columnas con valores faltantes
        numeric_data = numeric_data.dropna(axis=1)
        
        if len(numeric_data.columns) < 2:
            return {
                'recommended': columns[:min(2, len(columns))],
                'reasons': {},
                'excluded': {},
                'warning': 'No hay suficientes variables numéricas válidas'
            }
        
        # Calcular varianza normalizada
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(numeric_data)
        variances = np.var(scaled_data, axis=0)
        
        # Calcular matriz de correlación
        corr_matrix = numeric_data.corr().abs()
        
        # Rankear variables por varianza
        var_ranking = pd.Series(variances, index=numeric_data.columns).sort_values(ascending=False)
        
        # Seleccionar variables con alta varianza y baja correlación
        recommended = []
        reasons = {}
        excluded = {}
        
        for var in var_ranking.index:
            if len(recommended) >= max_vars:
                break
            
            # Verificar correlación con variables ya seleccionadas
            if len(recommended) == 0:
                recommended.append(var)
                variance_pct = (var_ranking[var] / var_ranking.sum()) * 100
                reasons[var] = f'Mayor varianza ({variance_pct:.1f}% de la información total)'
            else:
                # Calcular correlación máxima con variables ya seleccionadas
                max_corr = corr_matrix.loc[var, recommended].max()
                
                if max_corr < 0.85:  # Umbral de correlación
                    recommended.append(var)
                    variance_pct = (var_ranking[var] / var_ranking.sum()) * 100
                    reasons[var] = f'Buena varianza ({variance_pct:.1f}%) y baja correlación con otras variables'
                else:
                    correlated_with = corr_matrix.loc[var, recommended].idxmax()
                    excluded[var] = f'Alta correlación ({max_corr:.2f}) con {correlated_with} (información redundante)'
        
        # Si no tenemos suficientes variables recomendadas, agregar las siguientes
        if len(recommended) < 2 and len(numeric_data.columns) >= 2:
            remaining = [col for col in var_ranking.index if col not in recommended]
            for var in remaining[:2-len(recommended)]:
                recommended.append(var)
                reasons[var] = 'Variable adicional para mejorar análisis'
        
        return {
            'recommended': recommended,
            'reasons': reasons,
            'excluded': excluded,
            'warning': None
        }
        
    except Exception as e:
        print(f"Error en suggest_variables: {str(e)}")
        return {
            'recommended': columns[:min(max_vars, len(columns))],
            'reasons': {},
            'excluded': {},
            'warning': f'Error al analizar variables: {str(e)}'
        }


def auto_name_clusters(cluster_stats, selected_columns):
    """
    Genera nombres descriptivos automáticos para cada cluster
    
    Args:
        cluster_stats: lista de diccionarios con estadísticas por cluster
        selected_columns: lista de nombres de columnas usadas en el análisis
    
    Returns:
        lista de diccionarios con nombres y descripciones por cluster
    """
    try:
        names = []
        
        # Calcular medias globales
        global_means = {}
        for col in selected_columns:
            means = [stat[f'{col}_mean'] for stat in cluster_stats if f'{col}_mean' in stat and stat['label'] != -1]
            if means:
                global_means[col] = np.mean(means)
        
        # Filtrar clusters válidos (excluir ruido)
        valid_clusters = [c for c in cluster_stats if c.get('label', -1) != -1]
        
        if not valid_clusters:
            return [{
                'cluster': stat['label'],
                'name': f'Grupo {stat["label"]}',
                'description': f'{stat["size"]} elementos',
                'characteristics': []
            } for stat in cluster_stats]
        
        # Detectar variables monetarias (ingresos, gastos, compras, etc.)
        monetary_keywords = ['ingreso', 'gasto', 'compra', 'venta', 'precio', 'costo', 'monto', 
                           'salario', 'sueldo', 'renta', 'pago', 'factura', 'total', 'amount',
                           'price', 'income', 'expense', 'revenue', 'cost', 'payment']
        
        monetary_vars = []
        for col in selected_columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in monetary_keywords):
                monetary_vars.append(col)
        
        # Si no hay variables monetarias explícitas, usar todas las variables
        if not monetary_vars:
            monetary_vars = selected_columns
        
        # Calcular valores promedio de variables monetarias por cluster
        cluster_values = {}
        for cluster in valid_clusters:
            label = cluster['label']
            values = []
            for var in monetary_vars:
                mean_key = f'{var}_mean'
                if mean_key in cluster:
                    values.append(cluster[mean_key])
            if values:
                cluster_values[label] = np.mean(values)
        
        # Ordenar clusters por valor monetario promedio
        sorted_clusters = sorted(cluster_values.items(), key=lambda x: x[1])
        
        # Asignar nombres según posición en la escala monetaria
        n_clusters = len(sorted_clusters)
        class_names = []
        
        if n_clusters == 2:
            class_names = ['Clase Baja', 'Clase Alta']
        elif n_clusters == 3:
            class_names = ['Clase Baja', 'Clase Media', 'Clase Alta']
        elif n_clusters == 4:
            class_names = ['Clase Baja', 'Clase Media-Baja', 'Clase Media-Alta', 'Clase Alta']
        elif n_clusters >= 5:
            # Para 5 o más clusters, usar más granularidad
            if n_clusters == 5:
                class_names = ['Clase Muy Baja', 'Clase Baja', 'Clase Media', 'Clase Alta', 'Clase Muy Alta']
            else:
                # Para más de 5, usar numeración progresiva
                class_names = ['Clase Muy Baja']
                for i in range(1, n_clusters - 1):
                    if i < n_clusters // 2:
                        class_names.append(f'Clase Baja-{i}')
                    elif i == n_clusters // 2:
                        class_names.append('Clase Media')
                    else:
                        class_names.append(f'Clase Alta-{i - n_clusters // 2}')
                class_names.append('Clase Muy Alta')
                class_names = class_names[:n_clusters]
        
        # Crear mapeo de label a nombre de clase
        label_to_class = {}
        for idx, (label, _) in enumerate(sorted_clusters):
            if idx < len(class_names):
                label_to_class[label] = class_names[idx]
            else:
                # Si hay más clusters que nombres, usar numeración
                label_to_class[label] = f'Clase {idx + 1}'
        
        # Generar nombres y descripciones
        for cluster in cluster_stats:
            label = cluster['label']
            
            # Manejo especial para ruido en DBSCAN
            if label == -1:
                names.append({
                    'cluster': label,
                    'name': 'Ruido / Outliers',
                    'description': 'Puntos que no pertenecen a ningún grupo definido',
                    'characteristics': []
                })
                continue
            
            # Obtener nombre de clase
            class_name = label_to_class.get(label, f'Clase {label}')
            
            # Calcular valores promedio para descripción
            avg_values = []
            for var in monetary_vars[:3]:  # Mostrar hasta 3 variables
                mean_key = f'{var}_mean'
                if mean_key in cluster:
                    avg_val = cluster[mean_key]
                    # Formatear valores monetarios
                    if avg_val >= 1000:
                        formatted = f"${avg_val/1000:.1f}k"
                    else:
                        formatted = f"${avg_val:.0f}"
                    avg_values.append(f"{var}: {formatted}")
            
            description = f"Clientes {class_name.lower()} con {cluster['size']} elementos ({cluster['percentage']:.1f}% del total)"
            if avg_values:
                description += f". Promedio: {', '.join(avg_values)}"
            
            names.append({
                'cluster': label,
                'name': f'Clientes {class_name}',
                'description': description,
                'characteristics': [f"Promedio {var}: ${cluster.get(f'{var}_mean', 0):.0f}" for var in monetary_vars[:2]]
            })
        
        return names
        
    except Exception as e:
        print(f"Error en auto_name_clusters: {str(e)}")
        # Fallback a nombres simples
        return [{
            'cluster': stat['label'],
            'name': f'Grupo {stat["label"]}',
            'description': f'{stat["size"]} elementos',
            'characteristics': []
        } for stat in cluster_stats]


def generate_insights(cluster_stats, selected_columns, metrics, algorithm):
    """
    Genera insights automáticos en lenguaje natural sobre los resultados
    
    Args:
        cluster_stats: lista de estadísticas por cluster
        selected_columns: columnas usadas en el análisis
        metrics: métricas de calidad del clustering
        algorithm: algoritmo usado (kmeans/dbscan)
    
    Returns:
        lista de diccionarios con insights
    """
    insights = []
    
    try:
        # Filtrar ruido para análisis
        valid_clusters = [c for c in cluster_stats if c['label'] != -1]
        
        if not valid_clusters:
            return [{
                'type': 'warning',
                'icon': '⚠️',
                'title': 'Sin clusters válidos',
                'message': 'No se encontraron grupos definidos en los datos.'
            }]
        
        # 1. Insight sobre distribución de tamaño
        largest = max(valid_clusters, key=lambda x: x['size'])
        smallest = min(valid_clusters, key=lambda x: x['size'])
        
        if largest['percentage'] > 60:
            insights.append({
                'type': 'info',
                'icon': '📊',
                'title': 'Cluster dominante detectado',
                'message': f'El Grupo {largest["label"]} contiene {largest["percentage"]:.1f}% de tus datos. Esto puede indicar datos homogéneos o que necesitas más grupos para ver sub-segmentos.'
            })
        elif largest['size'] / smallest['size'] > 5:
            insights.append({
                'type': 'info',
                'icon': '⚖️',
                'title': 'Distribución desbalanceada',
                'message': f'El Grupo {largest["label"]} es {largest["size"] / smallest["size"]:.1f}x más grande que el Grupo {smallest["label"]}. Considera si esto refleja la realidad de tus datos.'
            })
        else:
            insights.append({
                'type': 'success',
                'icon': '✅',
                'title': 'Distribución equilibrada',
                'message': f'Los {len(valid_clusters)} grupos tienen tamaños similares, lo cual sugiere una segmentación balanceada.'
            })
        
        # 2. Insight sobre calidad de clustering
        if 'silhouette_score' in metrics:
            sil_score = metrics['silhouette_score']
            
            if sil_score > 0.7:
                insights.append({
                    'type': 'success',
                    'icon': '🎯',
                    'title': 'Excelente separación',
                    'message': f'Silhouette Score de {sil_score:.3f} indica que los grupos están muy bien definidos y separados.'
                })
            elif sil_score > 0.5:
                insights.append({
                    'type': 'success',
                    'icon': '✓',
                    'title': 'Buena separación',
                    'message': f'Silhouette Score de {sil_score:.3f} indica grupos bien definidos. Los resultados son confiables.'
                })
            elif sil_score > 0.25:
                insights.append({
                    'type': 'warning',
                    'icon': '⚠️',
                    'title': 'Separación moderada',
                    'message': f'Silhouette Score de {sil_score:.3f} sugiere que algunos puntos podrían pertenecer a múltiples grupos. Considera probar con diferente número de clusters.'
                })
            else:
                insights.append({
                    'type': 'error',
                    'icon': '❌',
                    'title': 'Separación débil',
                    'message': f'Silhouette Score de {sil_score:.3f} indica clusters poco definidos. Recomendamos: usar menos clusters, seleccionar diferentes variables, o verificar calidad de datos.'
                })
        
        # 3. Insights sobre variables más importantes
        if len(selected_columns) >= 2:
            # Calcular rangos de variación por variable entre clusters
            variations = {}
            for col in selected_columns:
                means = [c[f'{col}_mean'] for c in valid_clusters if f'{col}_mean' in c]
                if means and len(means) > 1:
                    variation = (max(means) - min(means)) / (min(means) if min(means) != 0 else 1)
                    variations[col] = variation
            
            if variations:
                most_variable = max(variations, key=variations.get)
                variation_pct = variations[most_variable] * 100
                
                insights.append({
                    'type': 'info',
                    'icon': '🔍',
                    'title': 'Variable más distintiva',
                    'message': f'"{most_variable}" muestra la mayor diferencia entre grupos ({variation_pct:.0f}% de variación), siendo el factor clave de segmentación.'
                })
        
        # 4. Insight específico para DBSCAN
        if algorithm == 'dbscan':
            noise_cluster = next((c for c in cluster_stats if c['label'] == -1), None)
            if noise_cluster and noise_cluster['percentage'] > 20:
                insights.append({
                    'type': 'warning',
                    'icon': '🔔',
                    'title': 'Alto porcentaje de outliers',
                    'message': f'{noise_cluster["percentage"]:.1f}% de los datos fueron clasificados como ruido. Considera ajustar los parámetros o usar K-Means si prefieres agrupar todos los puntos.'
                })
            elif noise_cluster and noise_cluster['percentage'] < 5:
                insights.append({
                    'type': 'success',
                    'icon': '✓',
                    'title': 'Pocos outliers detectados',
                    'message': f'Solo {noise_cluster["percentage"]:.1f}% de ruido. DBSCAN identificó grupos densos exitosamente.'
                })
        
        # 5. TAREA 3.3: Recomendaciones Contextuales Avanzadas
        recommendations = []
        
        # Recomendación basada en calidad de clustering
        if 'silhouette_score' in metrics:
            sil_score = metrics['silhouette_score']
            
            if sil_score < 0.3:
                recommendations.append({
                    'type': 'error',
                    'icon': '❌',
                    'title': 'Calidad baja de clustering',
                    'message': 'Los clusters no están bien separados. Esto puede deberse a:',
                    'actions': [
                        'Usar menos clusters (prueba con 2-3 en vez de más)',
                        'Seleccionar diferentes variables (usa las sugerencias inteligentes)',
                        'Verificar calidad de datos (revisa valores faltantes y outliers)',
                        'Considerar normalizar o transformar las variables'
                    ],
                    'priority': 'high'
                })
            elif sil_score < 0.5:
                recommendations.append({
                    'type': 'warning',
                    'icon': '⚠️',
                    'title': 'Calidad moderada - Mejorable',
                    'message': 'Los resultados son aceptables pero pueden mejorar:',
                    'actions': [
                        'Ajustar número de clusters (prueba ±1 del actual)',
                        'Revisar variables seleccionadas (elimina redundantes)',
                        'Verificar si hay outliers que afecten el análisis'
                    ],
                    'priority': 'medium'
                })
        
        # Recomendación basada en tamaño de clusters
        if any(c['percentage'] > 80 for c in valid_clusters):
            recommendations.append({
                'type': 'info',
                'icon': '📊',
                'title': 'Cluster dominante detectado',
                'message': 'Un cluster contiene la mayoría de los datos. Esto puede indicar:',
                'actions': [
                    'Datos muy homogéneos (normal en algunos casos)',
                    'Necesitas más clusters para ver sub-grupos (prueba aumentar K)',
                    'Alguna variable importante no está incluida en el análisis',
                    'Considera usar DBSCAN para detectar grupos de densidad variable'
                ],
                'priority': 'medium'
            })
        
        # Recomendación basada en número de clusters
        if len(valid_clusters) <= 2:
            recommendations.append({
                'type': 'tip',
                'icon': '💡',
                'title': 'Pocos grupos detectados',
                'message': 'Con solo 2 grupos, podrías estar perdiendo información:',
                'actions': [
                    'Prueba aumentar a 3-4 clusters en modo avanzado',
                    'Verifica si tus datos tienen más sub-segmentos',
                    'Considera agregar más variables al análisis'
                ],
                'priority': 'low'
            })
        elif len(valid_clusters) >= 7:
            recommendations.append({
                'type': 'tip',
                'icon': '💡',
                'title': 'Muchos grupos detectados',
                'message': 'Con 7+ grupos, la interpretación puede ser compleja:',
                'actions': [
                    'Considera reducir a 4-5 clusters para mejor interpretación',
                    'Agrupa clusters similares manualmente si es necesario',
                    'Usa los nombres automáticos para identificar patrones'
                ],
                'priority': 'low'
            })
        
        # Recomendación basada en métricas Davies-Bouldin
        if 'davies_bouldin_score' in metrics:
            db_score = metrics['davies_bouldin_score']
            
            if db_score > 2.0:
                recommendations.append({
                    'type': 'warning',
                    'icon': '⚠️',
                    'title': 'Clusters muy cercanos entre sí',
                    'message': f'Davies-Bouldin Index de {db_score:.2f} indica que los clusters están muy juntos:',
                    'actions': [
                        'Aumentar el número de clusters puede ayudar',
                        'Verificar si las variables están bien escaladas',
                        'Considerar usar DBSCAN si los grupos tienen formas complejas'
                    ],
                    'priority': 'medium'
                })
        
        # Agregar recomendaciones a insights
        insights.extend(recommendations)
        
        return insights
        
    except Exception as e:
        print(f"Error en generate_insights: {str(e)}")
        return [{
            'type': 'info',
            'icon': 'ℹ️',
            'title': 'Análisis completado',
            'message': f'Se identificaron {len(valid_clusters)} grupos en tus datos.'
        }]


# Función auxiliar para análisis rápido (Quick Start)
def quick_analysis_config(dataset, columns):
    """
    Genera configuración óptima automática para análisis rápido
    
    Returns:
        dict con configuración recomendada
    """
    try:
        # Sugerir variables
        var_suggestion = suggest_variables(dataset, columns, max_vars=5)
        recommended_vars = var_suggestion['recommended'][:4]  # Máximo 4 variables
        
        # Seleccionar algoritmo - Siempre usar K-Means por defecto
        # K-Means es más apropiado para análisis de grupos económicos de restaurantes
        # ya que proporciona resultados consistentes, interpretables y predecibles
        algorithm = 'kmeans'
        reason = 'K-Means es óptimo para la mayoría de casos y proporciona clusters claros e interpretables'
        
        return {
            'algorithm': algorithm,
            'selectedColumns': recommended_vars,
            'autoMode': True,
            'reason': reason,
            'datasetSize': n_samples
        }
        
    except Exception as e:
        print(f"Error en quick_analysis_config: {str(e)}")
        # Fallback seguro
        return {
            'algorithm': 'kmeans',
            'selectedColumns': columns[:min(3, len(columns))],
            'autoMode': True,
            'reason': 'Configuración por defecto',
            'datasetSize': len(dataset)
        }


# TAREA 1.1: Pre-análisis de Calidad de Datos
def analyze_data_quality(dataset, columns):
    """
    Analiza la calidad de los datos antes del clustering
    
    Detecta:
    - Valores faltantes por columna
    - Outliers extremos (método IQR)
    - Estadísticas descriptivas
    - Columnas con varianza cero
    - Distribuciones anormales
    
    Returns:
        dict con reporte de calidad y recomendaciones
    """
    try:
        df = pd.DataFrame(dataset)
        numeric_data = df[columns].apply(pd.to_numeric, errors='coerce')
        
        quality_report = {
            'overall_score': 100,  # Score de calidad (0-100)
            'warnings': [],
            'recommendations': [],
            'column_stats': {},
            'summary': {
                'total_rows': len(df),
                'total_columns': len(columns),
                'missing_values_total': 0,
                'outliers_total': 0
            }
        }
        
        # Analizar cada columna
        for col in columns:
            if col not in numeric_data.columns:
                continue
                
            col_data = numeric_data[col].dropna()
            
            if len(col_data) == 0:
                quality_report['column_stats'][col] = {
                    'status': 'error',
                    'message': 'Columna completamente vacía',
                    'missing_pct': 100.0
                }
                quality_report['overall_score'] -= 20
                quality_report['warnings'].append(f'⚠️ Columna "{col}" está completamente vacía')
                continue
            
            # Estadísticas básicas
            missing_count = numeric_data[col].isna().sum()
            missing_pct = (missing_count / len(numeric_data)) * 100
            
            # Detectar outliers usando IQR
            Q1 = col_data.quantile(0.25)
            Q3 = col_data.quantile(0.75)
            IQR = Q3 - Q1
            
            if IQR > 0:
                lower_bound = Q1 - 3 * IQR  # 3x IQR para outliers extremos
                upper_bound = Q3 + 3 * IQR
                outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
                outlier_count = len(outliers)
                outlier_pct = (outlier_count / len(col_data)) * 100
            else:
                outlier_count = 0
                outlier_pct = 0
            
            # Varianza
            variance = col_data.var()
            std_dev = col_data.std()
            
            # Detectar valores idénticos
            unique_ratio = col_data.nunique() / len(col_data)
            
            # Calcular score de calidad para esta columna
            col_score = 100
            col_warnings = []
            col_recommendations = []
            
            if missing_pct > 50:
                col_score -= 30
                col_warnings.append(f'⚠️ Más del 50% de valores faltantes ({missing_pct:.1f}%)')
                col_recommendations.append('Considera eliminar esta columna o usar imputación avanzada')
            elif missing_pct > 20:
                col_score -= 15
                col_warnings.append(f'⚠️ Valores faltantes significativos ({missing_pct:.1f}%)')
                col_recommendations.append('El sistema imputará valores faltantes automáticamente')
            
            if outlier_pct > 20:
                col_score -= 20
                col_warnings.append(f'⚠️ Muchos outliers detectados ({outlier_pct:.1f}%)')
                col_recommendations.append('Considera revisar o transformar esta variable')
            elif outlier_pct > 10:
                col_score -= 10
                col_warnings.append(f'⚠️ Algunos outliers detectados ({outlier_pct:.1f}%)')
            
            if variance == 0 or std_dev == 0:
                col_score -= 40
                col_warnings.append('❌ Varianza cero: todos los valores son idénticos')
                col_recommendations.append('Esta columna no aporta información para clustering')
            elif unique_ratio < 0.1:
                col_score -= 20
                col_warnings.append(f'⚠️ Poca variabilidad: solo {col_data.nunique()} valores únicos de {len(col_data)}')
            
            # Guardar estadísticas
            quality_report['column_stats'][col] = {
                'status': 'good' if col_score >= 70 else 'warning' if col_score >= 50 else 'error',
                'missing_count': int(missing_count),
                'missing_pct': float(missing_pct),
                'outlier_count': int(outlier_count),
                'outlier_pct': float(outlier_pct),
                'variance': float(variance) if not pd.isna(variance) else 0.0,
                'std_dev': float(std_dev) if not pd.isna(std_dev) else 0.0,
                'unique_ratio': float(unique_ratio),
                'mean': float(col_data.mean()) if not pd.isna(col_data.mean()) else 0.0,
                'median': float(col_data.median()) if not pd.isna(col_data.median()) else 0.0,
                'min': float(col_data.min()) if not pd.isna(col_data.min()) else 0.0,
                'max': float(col_data.max()) if not pd.isna(col_data.max()) else 0.0,
                'warnings': col_warnings,
                'recommendations': col_recommendations,
                'quality_score': max(0, col_score)
            }
            
            quality_report['summary']['missing_values_total'] += int(missing_count)
            quality_report['summary']['outliers_total'] += int(outlier_count)
            
            if col_warnings:
                quality_report['warnings'].extend([f'{col}: {w}' for w in col_warnings])
            
            if col_recommendations:
                quality_report['recommendations'].extend([f'{col}: {r}' for r in col_recommendations])
        
        # Calcular score general
        if len(quality_report['column_stats']) > 0:
            avg_col_score = np.mean([stats['quality_score'] for stats in quality_report['column_stats'].values()])
            quality_report['overall_score'] = max(0, min(100, avg_col_score))
        
        # Recomendaciones generales
        if quality_report['summary']['missing_values_total'] > len(df) * 0.1:
            quality_report['recommendations'].insert(0, '💡 Considera limpiar los datos antes del análisis para mejores resultados')
        
        if quality_report['overall_score'] < 50:
            quality_report['recommendations'].insert(0, '❌ Calidad de datos baja. Se recomienda limpiar el dataset antes de continuar')
        elif quality_report['overall_score'] < 70:
            quality_report['recommendations'].insert(0, '⚠️ Calidad de datos moderada. El análisis funcionará pero los resultados pueden mejorar con datos más limpios')
        else:
            quality_report['recommendations'].insert(0, '✅ Calidad de datos buena. Listo para análisis de clustering')
        
        return quality_report
        
    except Exception as e:
        print(f"Error en analyze_data_quality: {str(e)}")
        return {
            'overall_score': 0,
            'warnings': [f'Error al analizar calidad: {str(e)}'],
            'recommendations': ['Verifica el formato de los datos'],
            'column_stats': {},
            'summary': {}
        }


# TAREA 2.3: Validación Preventiva
def validate_before_analysis(dataset, columns, selected_columns=None):
    """
    Valida el dataset antes de ejecutar el análisis de clustering
    
    Checks:
    - Número mínimo de filas (< 20)
    - Correlación entre variables seleccionadas
    - Valores idénticos (> 50%)
    - Varianza cero en variables seleccionadas
    
    Returns:
        dict con validaciones y advertencias
    """
    try:
        df = pd.DataFrame(dataset)
        numeric_data = df[columns].apply(pd.to_numeric, errors='coerce')
        
        validation = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'can_proceed': True,
            'suggestions': []
        }
        
        n_rows = len(df)
        n_cols = len(columns)
        
        # Validación 1: Número mínimo de filas
        if n_rows < 20:
            validation['is_valid'] = False
            validation['errors'].append({
                'type': 'insufficient_data',
                'message': f'Dataset muy pequeño: {n_rows} filas',
                'detail': 'Se requieren al menos 20 filas para un análisis de clustering confiable',
                'severity': 'error'
            })
            validation['can_proceed'] = False
        
        # Validación 2: Número mínimo de columnas
        if n_cols < 2:
            validation['is_valid'] = False
            validation['errors'].append({
                'type': 'insufficient_columns',
                'message': f'Solo {n_cols} columna(s) numérica(s) disponible(s)',
                'detail': 'Se requieren al menos 2 columnas numéricas para clustering',
                'severity': 'error'
            })
            validation['can_proceed'] = False
        
        # Validación 3: Si hay variables seleccionadas, validar correlación
        if selected_columns and len(selected_columns) >= 2:
            selected_data = numeric_data[selected_columns].dropna()
            
            if len(selected_data) > 0:
                corr_matrix = selected_data.corr().abs()
                
                # Verificar si todas las variables están muy correlacionadas
                high_corr_pairs = []
                for i in range(len(selected_columns)):
                    for j in range(i+1, len(selected_columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if corr_val > 0.95:
                            high_corr_pairs.append({
                                'var1': selected_columns[i],
                                'var2': selected_columns[j],
                                'correlation': float(corr_val)
                            })
                
                if len(high_corr_pairs) == len(selected_columns) * (len(selected_columns) - 1) / 2:
                    validation['warnings'].append({
                        'type': 'high_correlation',
                        'message': 'Todas las variables seleccionadas están altamente correlacionadas',
                        'detail': 'Esto puede resultar en clusters poco informativos',
                        'severity': 'warning',
                        'suggestion': 'Considera seleccionar variables con menor correlación'
                    })
                
                elif high_corr_pairs:
                    validation['warnings'].append({
                        'type': 'high_correlation',
                        'message': f'{len(high_corr_pairs)} par(es) de variables altamente correlacionadas',
                        'detail': ', '.join([f'{p["var1"]}-{p["var2"]} ({p["correlation"]:.2f})' for p in high_corr_pairs[:3]]),
                        'severity': 'warning',
                        'suggestion': 'Considera eliminar una variable de cada par altamente correlacionado'
                    })
                
                # Validación 4: Valores idénticos
                for col in selected_columns:
                    if col in selected_data.columns:
                        unique_ratio = selected_data[col].nunique() / len(selected_data)
                        
                        if unique_ratio < 0.1:
                            validation['warnings'].append({
                                'type': 'low_variability',
                                'message': f'Variable "{col}" tiene poca variabilidad',
                                'detail': f'Solo {selected_data[col].nunique()} valores únicos de {len(selected_data)} ({unique_ratio*100:.1f}%)',
                                'severity': 'warning',
                                'suggestion': 'Esta variable puede no ser útil para clustering'
                            })
                        
                        # Varianza cero
                        if selected_data[col].var() == 0:
                            validation['errors'].append({
                                'type': 'zero_variance',
                                'message': f'Variable "{col}" tiene varianza cero',
                                'detail': 'Todos los valores son idénticos',
                                'severity': 'error'
                            })
                            validation['can_proceed'] = False
        
        # Validación 5: Ratio filas/columnas
        if n_rows / max(n_cols, 1) < 5:
            validation['warnings'].append({
                'type': 'low_ratio',
                'message': 'Ratio filas/columnas muy bajo',
                'detail': f'{n_rows} filas / {n_cols} columnas = {n_rows/max(n_cols,1):.1f}',
                'severity': 'warning',
                'suggestion': 'Se recomienda tener al menos 5 filas por columna para clustering confiable'
            })
        
        # Generar sugerencias generales
        if validation['errors']:
            validation['suggestions'].append('❌ Corrige los errores antes de continuar')
        elif validation['warnings']:
            validation['suggestions'].append('⚠️ Revisa las advertencias. Puedes continuar pero los resultados pueden no ser óptimos')
        else:
            validation['suggestions'].append('✅ Datos validados correctamente. Listo para análisis')
        
        return validation
        
    except Exception as e:
        print(f"Error en validate_before_analysis: {str(e)}")
        return {
            'is_valid': False,
            'warnings': [],
            'errors': [{
                'type': 'validation_error',
                'message': f'Error al validar datos: {str(e)}',
                'severity': 'error'
            }],
            'can_proceed': False,
            'suggestions': ['Verifica el formato de los datos']
        }

