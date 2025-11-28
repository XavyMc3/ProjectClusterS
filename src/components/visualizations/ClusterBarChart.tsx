import { ResponsiveBar } from '@nivo/bar';
import { motion } from 'framer-motion';
import { useClusteringData } from './useClusteringData';
import { LoadingSpinner } from './LoadingSpinner';
import { ErrorMessage } from './ErrorMessage';

/**
 * Componente de gráfico de barras para distribución de clusters
 * Muestra cuántos elementos hay en cada cluster
 * 
 * Análisis: UNIVARIADO (distribución de una variable categórica: cluster)
 */
export function ClusterBarChart() {
  const { stats, algorithm, clusterNames, loading, error } = useClusteringData();
  
  // Función helper para obtener nombre del cluster
  const getClusterName = (label: number): string => {
    const nameInfo = clusterNames.find(n => n.cluster === label);
    return nameInfo?.name || `Cluster ${label}`;
  };

  if (loading) return <LoadingSpinner />;
  if (error || !stats || stats.length === 0) {
    return <ErrorMessage message={error || 'No hay estadísticas de clusters disponibles'} />;
  }

  // Calcular el total para validación
  const totalSize = stats.reduce((sum, cluster) => sum + cluster.size, 0);

  // Preparar datos para Nivo
  const barData = stats
    .filter(cluster => cluster.label !== -1) // Excluir ruido
    .map((cluster) => ({
      cluster: getClusterName(cluster.label),
      clusterLabel: cluster.label.toString(),
      Elementos: cluster.size,
      percentage: cluster.percentage,
    }));

  // Colores personalizados
  const colors = ['#66c2a5', '#fc8d62', '#8da0cb', '#e78ac3', '#a6d854', '#ffd92f', '#e5c494'];

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5 }}
      className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm"
    >
      <div className="mb-6">
        <h3 className="text-xl font-bold text-slate-900 mb-2">
          Distribución de Clientes por Cluster
        </h3>
        <p className="text-sm text-slate-600 mb-1">
          {algorithm?.toUpperCase() || 'Clustering'} - {totalSize} elementos en {stats.filter(s => s.label !== -1).length} clusters
        </p>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span>El tamaño de cada barra representa la cantidad de elementos en cada cluster</span>
        </div>
      </div>

      <div className="w-full h-96 bg-slate-50 rounded-lg p-4">
        <ResponsiveBar
          data={barData}
          keys={['Elementos']}
          indexBy="cluster"
          margin={{ top: 30, right: 40, bottom: 80, left: 70 }}
          padding={0.4}
          valueScale={{ type: 'linear' }}
          indexScale={{ type: 'band', round: true }}
          colors={(bar) => colors[parseInt(bar.data.clusterLabel) % colors.length]}
          borderColor={{
            from: 'color',
            modifiers: [['darker', 1.8]],
          }}
          borderWidth={2}
          axisTop={null}
          axisRight={null}
          axisBottom={{
            tickSize: 5,
            tickPadding: 10,
            tickRotation: -25,
            legend: 'Clusters',
            legendPosition: 'middle',
            legendOffset: 65,
            format: (value) => value,
          }}
          axisLeft={{
            tickSize: 5,
            tickPadding: 8,
            tickRotation: 0,
            legend: 'Número de Elementos',
            legendPosition: 'middle',
            legendOffset: -55,
            format: (value) => {
              if (value >= 1000) return `${(value / 1000).toFixed(1)}k`;
              return value.toString();
            },
          }}
          labelSkipWidth={12}
          labelSkipHeight={12}
          labelTextColor={{
            from: 'color',
            modifiers: [['darker', 2.5]],
          }}
          label={(d) => {
            const barItem = barData.find(b => b.cluster === d.id);
            const percentage = barItem?.percentage;
            if (percentage !== undefined && !isNaN(percentage)) {
              return `${d.value} (${percentage.toFixed(1)}%)`;
            }
            return `${d.value}`;
          }}
          animate={true}
          motionConfig={{
            stiffness: 90,
            damping: 15,
          }}
          enableGridY={true}
          gridYValues={5}
          tooltip={({ indexValue, value, data }) => (
            <div className="bg-white px-4 py-3 shadow-xl rounded-lg border-2 border-slate-200 min-w-[180px]">
              <div className="flex items-center gap-2 mb-2">
                <div 
                  className="w-4 h-4 rounded-full border-2 border-slate-300" 
                  style={{ backgroundColor: colors[parseInt(data.clusterLabel) % colors.length] }}
                />
                <strong className="text-slate-900 font-semibold">{indexValue}</strong>
              </div>
              <div className="text-sm text-slate-700 space-y-1 border-t border-slate-100 pt-2 mt-2">
                <div className="flex justify-between">
                  <span className="text-slate-600">Elementos:</span>
                  <span className="font-bold text-slate-900">{value}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Porcentaje:</span>
                  <span className="font-bold text-slate-900">{data.percentage.toFixed(1)}%</span>
                </div>
                <div className="pt-1 mt-1 border-t border-slate-100">
                  <div className="text-xs text-slate-500">
                    {((data.percentage / 100) * totalSize).toFixed(0)} de {totalSize} total
                  </div>
                </div>
              </div>
            </div>
          )}
        />
      </div>

      {/* Stats mejorados con más información */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats
          .filter(cluster => cluster.label !== -1)
          .sort((a, b) => b.size - a.size)
          .map((cluster) => (
            <motion.div
              key={cluster.label}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: cluster.label * 0.1 }}
              className="bg-slate-50 border border-slate-200 rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="flex items-center gap-2 mb-2">
                <div 
                  className="w-4 h-4 rounded-full border-2 border-white shadow-sm" 
                  style={{ backgroundColor: colors[cluster.label % colors.length] }}
                />
                <span className="font-semibold text-slate-900 text-sm">{getClusterName(cluster.label)}</span>
              </div>
              <div className="text-2xl font-bold text-slate-900 mb-1">{cluster.size}</div>
              <div className="text-xs text-slate-600">({cluster.percentage.toFixed(1)}% del total)</div>
              <div className="mt-2 pt-2 border-t border-slate-200">
                <div className="w-full bg-slate-200 rounded-full h-2">
                  <div 
                    className="h-2 rounded-full transition-all duration-500"
                    style={{ 
                      width: `${cluster.percentage}%`,
                      backgroundColor: colors[cluster.label % colors.length]
                    }}
                  />
                </div>
              </div>
            </motion.div>
          ))}
      </div>
    </motion.div>
  );
}

