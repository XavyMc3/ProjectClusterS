import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { LoadingSpinner } from './LoadingSpinner';
import { ErrorMessage } from './ErrorMessage';
import type { ClusterStats } from './types';
import { API_URL } from '../../config/api';

interface Recommendations {
  marketing: {
    segmentacion: string[];
    estrategias: string[];
    mensajeria: string[];
  };
  operaciones: {
    optimizacion: string[];
    recursos: string[];
    procesos: string[];
  };
  insights: string[];
}

interface RecommendationsPanelProps {
  clusterStats: ClusterStats[];
  variables: string[];
  algorithm: string;
  metrics: Record<string, number>;
}

export function RecommendationsPanel({
  clusterStats,
  variables,
  algorithm,
  metrics
}: RecommendationsPanelProps) {
  const [recommendations, setRecommendations] = useState<Recommendations | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [displayedText, setDisplayedText] = useState('');
  const [isAnimating, setIsAnimating] = useState(false);

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const fetchRecommendations = async () => {
    setLoading(true);
    setError(null);

    try {
      // Obtener datos del análisis desde sessionStorage
      const resultsRaw = sessionStorage.getItem('clustering_results');
      if (!resultsRaw) {
        throw new Error('No hay resultados de clustering disponibles');
      }

      const results = JSON.parse(resultsRaw);
      const datasetInfo = {
        filename: sessionStorage.getItem('clustering_filename') || 'dataset',
        rows: clusterStats.reduce((sum, s) => sum + s.size, 0),
      };

      // Obtener nombres de clusters monetarios
      const clusterNames = results.cluster_names || [];

      // Preparar datos en formato correcto
      const requestData = {
        clusterStats: clusterStats.map(stat => ({
          label: stat.label,
          size: stat.size,
          percentage: stat.percentage,
          ...Object.keys(stat).reduce((acc, key) => {
            if (key !== 'label' && key !== 'size' && key !== 'percentage') {
              acc[key] = stat[key];
            }
            return acc;
          }, {} as Record<string, number>)
        })),
        variables: variables,
        algorithm: algorithm || 'kmeans',
        metrics: metrics || {},
        datasetInfo: datasetInfo,
        clusterNames: clusterNames,  // Incluir nombres monetarios
      };

      console.log('Enviando solicitud de recomendaciones:', {
        clusterStatsCount: requestData.clusterStats.length,
        variables: requestData.variables,
        algorithm: requestData.algorithm,
      });

      const response = await fetch(`${API_URL}/recommendations`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const errorMessage = errorData.error || `Error del servidor: ${response.status}`;
        console.error('Error en respuesta:', errorMessage);
        throw new Error(errorMessage);
      }

      const data = await response.json();
      if (data.success) {
        setRecommendations(data.recommendations);
        // Iniciar animación de texto
        setIsAnimating(true);
      } else {
        throw new Error(data.error || 'Error al obtener recomendaciones');
      }
    } catch (err) {
      console.error('Error al obtener recomendaciones:', err);
      setError(err instanceof Error ? err.message : 'Error desconocido');
    } finally {
      setLoading(false);
    }
  };

  // Efecto para animación de texto tipo máquina de escribir
  useEffect(() => {
    if (!recommendations || !isAnimating) return;

    const fullText = JSON.stringify(recommendations, null, 2);
    let currentIndex = 0;

    const interval = setInterval(() => {
      if (currentIndex < fullText.length) {
        setDisplayedText(fullText.slice(0, currentIndex + 1));
        currentIndex++;
      } else {
        setIsAnimating(false);
        clearInterval(interval);
      }
    }, 5); // Velocidad de escritura (ms por carácter)

    return () => clearInterval(interval);
  }, [recommendations, isAnimating]);

  if (loading) {
    return (
      <div className="bg-white border border-slate-200 rounded-lg p-8 shadow-sm">
        <LoadingSpinner />
        <p className="text-center text-slate-600 mt-4">
          Generando recomendaciones personalizadas con IA...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm">
        <ErrorMessage message={error} />
        <button
          onClick={fetchRecommendations}
          className="mt-4 px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-colors"
        >
          Reintentar
        </button>
      </div>
    );
  }

  if (!recommendations) {
    return null;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="bg-gradient-to-br from-white to-slate-50 border-2 border-teal-200 rounded-lg p-6 shadow-lg"
    >
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-12 h-12 bg-teal-100 rounded-full flex items-center justify-center">
            <svg className="w-6 h-6 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <div>
            <h3 className="text-2xl font-bold text-slate-900">
              Recomendaciones Inteligentes
            </h3>
            <p className="text-sm text-slate-600">
              Estrategias personalizadas basadas en tu análisis de clustering
            </p>
          </div>
        </div>
      </div>

      {/* Contenedor único con todas las recomendaciones */}
      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm max-h-[600px] overflow-y-auto">
        {/* Marketing Section */}
        <div className="mb-6">
          <div className="flex items-center gap-2 mb-4">
            <svg className="w-5 h-5 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <h4 className="text-lg font-semibold text-slate-900">Estrategias de Marketing</h4>
          </div>

          <div className="space-y-4">
            {Object.entries(recommendations.marketing).map(([key, items]) => (
              <div key={key}>
                <h5 className="font-semibold text-slate-700 mb-2 capitalize text-sm">
                  {key.replace(/([A-Z])/g, ' $1').trim()}:
                </h5>
                <ul className="space-y-2">
                  {items.map((item, idx) => (
                    <motion.li
                      key={idx}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.05 }}
                      className="flex items-start gap-2 p-2 bg-slate-50 rounded hover:bg-slate-100 transition-colors"
                    >
                      <span className="text-teal-500 font-bold mt-0.5">•</span>
                      <span className="text-slate-700 flex-1 text-sm">{item}</span>
                    </motion.li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Operations Section */}
        <div className="mb-6">
          <div className="flex items-center gap-2 mb-4">
            <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <h4 className="text-lg font-semibold text-slate-900">Optimización Operativa</h4>
          </div>

          <div className="space-y-4">
            {Object.entries(recommendations.operaciones).map(([key, items]) => (
              <div key={key}>
                <h5 className="font-semibold text-slate-700 mb-2 capitalize text-sm">
                  {key.replace(/([A-Z])/g, ' $1').trim()}:
                </h5>
                <ul className="space-y-2">
                  {items.map((item, idx) => (
                    <motion.li
                      key={idx}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.05 }}
                      className="flex items-start gap-2 p-2 bg-slate-50 rounded hover:bg-slate-100 transition-colors"
                    >
                      <span className="text-blue-500 font-bold mt-0.5">•</span>
                      <span className="text-slate-700 flex-1 text-sm">{item}</span>
                    </motion.li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Insights Section */}
        <div>
          <div className="flex items-center gap-2 mb-4">
            <svg className="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <h4 className="text-lg font-semibold text-slate-900">Insights Clave</h4>
          </div>

          <ul className="space-y-3">
            {recommendations.insights.map((insight, idx) => (
              <motion.li
                key={idx}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.05 }}
                className="flex items-start gap-3 p-3 bg-amber-50 border-l-4 border-amber-400 rounded"
              >
                <span className="text-amber-600 font-bold mt-0.5">→</span>
                <span className="text-slate-700 flex-1">{insight}</span>
              </motion.li>
            ))}
          </ul>
        </div>
      </div>

      {/* Footer con cursor animado si está generando */}
      {isAnimating && (
        <div className="mt-4 flex items-center gap-2 text-sm text-slate-600">
          <span>Generando</span>
          <motion.span
            animate={{ opacity: [1, 0] }}
            transition={{ duration: 0.8, repeat: Infinity }}
            className="font-bold"
          >
            ...
          </motion.span>
        </div>
      )}

      <div className="mt-6 p-4 bg-teal-50 border border-teal-200 rounded-lg">
        <p className="text-xs text-teal-800 flex items-center gap-2">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span>
            Estas recomendaciones fueron generadas por IA basándose en los resultados de tu análisis.
            Considera ajustarlas según el contexto específico de tu negocio.
          </span>
        </p>
      </div>
    </motion.div>
  );
}
