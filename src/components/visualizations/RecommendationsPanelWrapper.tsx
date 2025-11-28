import { RecommendationsPanel } from './RecommendationsPanel';
import { useClusteringData } from './useClusteringData';
import { LoadingSpinner } from './LoadingSpinner';
import { ErrorMessage } from './ErrorMessage';

/**
 * Wrapper component que obtiene los datos de clustering y los pasa a RecommendationsPanel
 */
export function RecommendationsPanelWrapper() {
  const { data, stats, metrics, algorithm, loading, error } = useClusteringData();

  if (loading) {
    return (
      <div className="bg-white border border-slate-200 rounded-lg p-8">
        <LoadingSpinner />
      </div>
    );
  }

  if (error || !data || !stats || stats.length === 0) {
    return (
      <div className="bg-white border border-slate-200 rounded-lg p-6">
        <ErrorMessage message={error || 'No hay datos disponibles para generar recomendaciones'} />
      </div>
    );
  }

  return (
    <RecommendationsPanel
      clusterStats={stats}
      variables={data.columns}
      algorithm={algorithm}
      metrics={metrics}
    />
  );
}

