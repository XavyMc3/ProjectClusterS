/**
 * Exportaciones centralizadas de componentes de visualización
 */

// Tipos
export type {
  ClusteringData,
  ClusterStats,
  ClusterMetrics,
  VisualizationProps,
  ScatterPlotProps,
  BarChartProps,
  VariableDistributionProps,
} from './types';

// Hook
export { useClusteringData } from './useClusteringData';

// Componentes de UI
export { LoadingSpinner } from './LoadingSpinner';
export { ErrorMessage } from './ErrorMessage';

// Componentes de visualización
export { ScatterPlot } from './ScatterPlot';
export { ClusterBarChart } from './ClusterBarChart';
export { VariableDistribution } from './VariableDistribution';
export { RecommendationsPanel } from './RecommendationsPanel';
export { RecommendationsPanelWrapper } from './RecommendationsPanelWrapper';

