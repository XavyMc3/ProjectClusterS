import { useState, useEffect } from 'react';
import type { ClusteringData, ClusterStats, ClusterMetrics } from './types';

interface ClusterName {
  cluster: number;
  name: string;
  description: string;
  characteristics: string[];
}

interface ClusteringDataHook {
  data: ClusteringData | null;
  stats: ClusterStats[];
  metrics: ClusterMetrics;
  algorithm: string;
  clusterNames: ClusterName[];
  loading: boolean;
  error: string | null;
}

/**
 * Hook personalizado para cargar datos de clustering desde sessionStorage
 * 
 * Carga:
 * - clustering_data_with_labels: Dataset completo con labels
 * - clustering_results: Métricas y estadísticas
 * - clustering_algorithm: Algoritmo usado (kmeans/dbscan)
 */
export function useClusteringData(): ClusteringDataHook {
  const [data, setData] = useState<ClusteringData | null>(null);
  const [stats, setStats] = useState<ClusterStats[]>([]);
  const [metrics, setMetrics] = useState<ClusterMetrics>({});
  const [algorithm, setAlgorithm] = useState<string>('');
  const [clusterNames, setClusterNames] = useState<ClusterName[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    try {
      // Cargar dataset completo con labels
      const dataRaw = sessionStorage.getItem('clustering_data_with_labels');
      const resultsRaw = sessionStorage.getItem('clustering_results');
      const algoRaw = sessionStorage.getItem('clustering_algorithm');

      if (!dataRaw || !resultsRaw) {
        setError('No hay datos de clustering disponibles. Ejecuta un análisis primero.');
        setLoading(false);
        return;
      }

      // Parsear datos
      const clusteringData = JSON.parse(dataRaw) as ClusteringData;
      const results = JSON.parse(resultsRaw);

      // Validar estructura
      if (!clusteringData.data || !clusteringData.labels || !clusteringData.columns) {
        setError('Estructura de datos inválida');
        setLoading(false);
        return;
      }

      if (clusteringData.data.length !== clusteringData.labels.length) {
        setError('Inconsistencia: número de datos no coincide con número de labels');
        setLoading(false);
        return;
      }

      // Establecer datos
      setData(clusteringData);
      setStats(results.cluster_stats || []);
      setMetrics(results.metrics || {});
      setAlgorithm(algoRaw || 'kmeans');
      setClusterNames(results.cluster_names || []);
      
      console.log('✅ useClusteringData: Datos cargados exitosamente');
      console.log(`   - ${clusteringData.data.length} puntos`);
      console.log(`   - ${clusteringData.columns.length} variables`);
      console.log(`   - ${results.cluster_stats?.length || 0} clusters`);
      console.log(`   - ${results.cluster_names?.length || 0} nombres de clusters`);

    } catch (err) {
      console.error('❌ Error al cargar datos de clustering:', err);
      setError(err instanceof Error ? err.message : 'Error desconocido');
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, stats, metrics, algorithm, clusterNames, loading, error };
}

