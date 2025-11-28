import { ResponsiveBar } from '@nivo/bar';
import { motion } from 'framer-motion';
import { useClusteringData } from './useClusteringData';
import { LoadingSpinner } from './LoadingSpinner';
import { ErrorMessage } from './ErrorMessage';

/**
 * Componente de distribución de variables
 * Muestra la distribución de cada variable, separada por cluster
 * 
 * Análisis: UNIVARIADO (distribución de cada variable individual)
 */
export function VariableDistribution() {
  const { data, stats, clusterNames, loading, error } = useClusteringData();
  
  // Función helper para obtener nombre del cluster
  const getClusterName = (label: number): string => {
    const nameInfo = clusterNames.find(n => n.cluster === label);
    return nameInfo?.name || `Cluster ${label}`;
  };
  
  // Función helper para obtener nombre corto del cluster (sin "Clientes")
  const getClusterShortName = (label: number): string => {
    const nameInfo = clusterNames.find(n => n.cluster === label);
    if (nameInfo) {
      // Remover "Clientes " del inicio si existe
      return nameInfo.name.replace(/^Clientes\s+/, '');
    }
    return `C${label}`;
  };

  if (loading) return <LoadingSpinner />;
  if (error || !data || !stats || stats.length === 0) {
    return <ErrorMessage message={error || 'No hay datos disponibles'} />;
  }

  // Preparar datos para cada variable
  const variableStats = data.columns.map((varName) => {
    const clusterValues = stats
      .filter(cluster => cluster.label !== -1) // Excluir ruido en DBSCAN
      .map((cluster) => ({
        cluster: cluster.label,
        mean: cluster[`${varName}_mean`] || 0,
        std: cluster[`${varName}_std`] || 0,
      }));

    return {
      variable: varName,
      clusters: clusterValues,
    };
  });

  // Colores personalizados
  const colors = ['#66c2a5', '#fc8d62', '#8da0cb', '#e78ac3', '#a6d854', '#ffd92f', '#e5c494'];

  // Calcular estadísticas globales para comparación
  const globalStats = data.columns.map((varName) => {
    const varIndex = data.columns.indexOf(varName);
    const allValues = data.data.map(row => row[varIndex]).filter(v => !isNaN(v));
    return {
      variable: varName,
      globalMean: allValues.reduce((a, b) => a + b, 0) / allValues.length,
      globalMin: Math.min(...allValues),
      globalMax: Math.max(...allValues),
    };
  });

  return (
    <div className="space-y-6">
      <div className="mb-6">
        <h3 className="text-xl font-bold text-slate-900 mb-2">
          Análisis Comparativo por Variable
        </h3>
        <p className="text-sm text-slate-600 mb-1">
          Comparación de valores promedio de cada variable entre clusters
        </p>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          <span>Compara cómo cada cluster se diferencia en cada variable</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {variableStats.map((varStat, index) => {
          const globalStat = globalStats.find(g => g.variable === varStat.variable);
          
          // Preparar datos para Nivo
          const barData = varStat.clusters
            .sort((a, b) => b.mean - a.mean) // Ordenar por valor descendente
            .map(c => ({
              cluster: getClusterShortName(c.cluster),
              clusterLabel: c.cluster,
              clusterFullName: getClusterName(c.cluster),
              valor: c.mean,
            }));

          // Encontrar el cluster con mayor y menor valor
          const maxCluster = varStat.clusters.reduce((max, c) => c.mean > max.mean ? c : max);
          const minCluster = varStat.clusters.reduce((min, c) => c.mean < min.mean ? c : min);

          return (
            <motion.div
              key={varStat.variable}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: index * 0.1 }}
              className="bg-white border border-slate-200 rounded-lg p-5 shadow-sm hover:shadow-md transition-shadow"
            >
              <div className="mb-4">
                <h4 className="font-bold text-slate-900 mb-2 capitalize text-lg">
                  {varStat.variable}
                </h4>
                {globalStat && (
                  <div className="text-xs text-slate-500 mb-3">
                    Promedio global: <span className="font-semibold text-slate-700">{globalStat.globalMean.toFixed(2)}</span>
                  </div>
                )}
              </div>

              <div className="w-full h-56 bg-slate-50 rounded-lg p-3">
                <ResponsiveBar
                  data={barData}
                  keys={['valor']}
                  indexBy="cluster"
                  margin={{ top: 15, right: 15, bottom: 50, left: 60 }}
                  padding={0.35}
                  valueScale={{ type: 'linear' }}
                  indexScale={{ type: 'band', round: true }}
                  colors={(bar) => colors[bar.data.clusterLabel % colors.length]}
                  borderColor={{
                    from: 'color',
                    modifiers: [['darker', 1.8]],
                  }}
                  borderWidth={2}
                  axisTop={null}
                  axisRight={null}
                  axisBottom={{
                    tickSize: 5,
                    tickPadding: 8,
                    tickRotation: 0,
                  }}
                  axisLeft={{
                    tickSize: 5,
                    tickPadding: 8,
                    tickRotation: 0,
                    format: (value) => {
                      if (Math.abs(value) >= 1000) {
                        return `${(value / 1000).toFixed(1)}k`;
                      }
                      return value.toFixed(1);
                    },
                  }}
                  labelSkipWidth={12}
                  labelSkipHeight={12}
                  labelTextColor={{
                    from: 'color',
                    modifiers: [['darker', 2.5]],
                  }}
                  label={(d) => d.value.toFixed(1)}
                  animate={true}
                  motionConfig={{
                    stiffness: 90,
                    damping: 15,
                  }}
                  enableGridY={true}
                  gridYValues={4}
                  tooltip={({ indexValue, value, data }) => {
                    const clusterInfo = varStat.clusters.find(c => c.cluster === data.clusterLabel);
                    const diffFromGlobal = globalStat ? ((value - globalStat.globalMean) / globalStat.globalMean * 100) : 0;
                    return (
                      <div className="bg-white px-4 py-3 shadow-xl rounded-lg border-2 border-slate-200 min-w-[200px]">
                        <div className="flex items-center gap-2 mb-2">
                          <div 
                            className="w-4 h-4 rounded-full border-2 border-white" 
                            style={{ backgroundColor: colors[data.clusterLabel % colors.length] }}
                          />
                          <strong className="text-slate-900 font-semibold">{(data as any).clusterFullName || indexValue}</strong>
                        </div>
                        <div className="text-sm text-slate-700 space-y-1 border-t border-slate-100 pt-2 mt-2">
                          <div className="flex justify-between">
                            <span className="text-slate-600">Valor promedio:</span>
                            <span className="font-bold text-slate-900">{value.toFixed(2)}</span>
                          </div>
                          {globalStat && (
                            <div className="flex justify-between">
                              <span className="text-slate-600">vs. Global:</span>
                              <span className={`font-medium ${diffFromGlobal > 0 ? 'text-green-600' : 'text-red-600'}`}>
                                {diffFromGlobal > 0 ? '+' : ''}{diffFromGlobal.toFixed(1)}%
                              </span>
                            </div>
                          )}
                          {clusterInfo && (
                            <div className="pt-1 mt-1 border-t border-slate-100 text-xs text-slate-500">
                              Desv. estándar: {clusterInfo.std.toFixed(2)}
                            </div>
                          )}
                        </div>
                      </div>
                    );
                  }}
                />
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}

