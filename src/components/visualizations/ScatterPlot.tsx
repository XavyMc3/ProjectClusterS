import { ResponsiveScatterPlot } from '@nivo/scatterplot';
import { motion } from 'framer-motion';
import { useClusteringData } from './useClusteringData';
import { LoadingSpinner } from './LoadingSpinner';
import { ErrorMessage } from './ErrorMessage';
import type { ScatterPlotProps } from './types';

/**
 * Componente de gráfico de dispersión (Scatter Plot) 2D mejorado
 * Muestra la relación entre dos variables con puntos coloreados por cluster
 * Incluye selector de variables y mejor visualización
 * 
 * Análisis: BIVARIADO (relación entre 2 variables)
 */
export function ScatterPlot({ xVar, yVar }: Partial<ScatterPlotProps> = {}) {
  const { data, stats, clusterNames, loading, error } = useClusteringData();
  
  // Función helper para obtener nombre del cluster
  const getClusterName = (label: number): string => {
    if (label === -1) return 'Ruido';
    const nameInfo = clusterNames.find(n => n.cluster === label);
    return nameInfo?.name || `Cluster ${label}`;
  };

  if (loading) return <LoadingSpinner />;
  if (error || !data) return <ErrorMessage message={error || 'No hay datos disponibles'} />;

  // Usar siempre las primeras dos variables (sin selectores)
  const xVariable = data.columns[0];
  const yVariable = data.columns[1];
  const xIndex = data.columns.indexOf(xVariable);
  const yIndex = data.columns.indexOf(yVariable);

  if (xIndex === -1 || yIndex === -1) {
    return <ErrorMessage message="Variables seleccionadas no encontradas en el dataset" />;
  }

  // Paleta de colores mejorada y más distintiva
  const colors = [
    '#0ea5e9', // Azul brillante
    '#f59e0b', // Ámbar
    '#10b981', // Verde esmeralda
    '#ef4444', // Rojo
    '#8b5cf6', // Púrpura
    '#ec4899', // Rosa
    '#14b8a6', // Turquesa
    '#f97316', // Naranja
    '#6366f1', // Índigo
    '#84cc16', // Lima
  ];

  // Transformar datos al formato de Nivo
  // Agrupar por cluster
  const clusterMap = new Map<number, Array<{ x: number; y: number; id: string }>>();
  
  data.labels.forEach((label, index) => {
    if (!clusterMap.has(label)) {
      clusterMap.set(label, []);
    }
    clusterMap.get(label)!.push({
      x: data.data[index][xIndex],
      y: data.data[index][yIndex],
      id: `point-${index}`,
    });
  });

  // Crear mapeo de colores por label - ordenar clusters por label para consistencia
  const sortedStats = [...stats].filter(s => s.label !== -1).sort((a, b) => a.label - b.label);
  const colorMap = new Map<number, string>();
  sortedStats.forEach((stat, idx) => {
    colorMap.set(stat.label, colors[idx % colors.length]);
  });
  if (stats.some(s => s.label === -1)) {
    colorMap.set(-1, '#94a3b8'); // Gris para ruido
  }

  // Convertir a formato Nivo y ordenar por tamaño de cluster
  const nivoData = Array.from(clusterMap.entries())
    .sort((a, b) => b[1].length - a[1].length) // Ordenar por tamaño descendente
    .map(([label, points]) => {
      const clusterStat = stats.find(s => s.label === label);
      const assignedColor = colorMap.get(label) || colors[Math.abs(label) % colors.length];
      return {
        id: getClusterName(label),
        data: points,
        size: points.length,
        label: label,
        color: assignedColor,
      };
    });
  
  // Crear esquema de colores para Nivo (array de colores en orden de nivoData)
  const colorScheme = nivoData.map(d => d.color);

  // Obtener estadísticas para tooltip mejorado
  const getClusterInfo = (label: number) => {
    return stats.find(s => s.label === label);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm"
    >
      <div className="mb-6">
        <h3 className="text-xl font-bold text-slate-900 mb-2">
          Visualización de Clusters
        </h3>
        <p className="text-sm text-slate-600">
          Gráfico de dispersión mostrando la relación entre {xVariable} y {yVariable}. Cada color representa un segmento de clientes diferente.
        </p>
      </div>
      
      <div className="w-full h-[500px] bg-slate-50 rounded-lg p-4">
        <ResponsiveScatterPlot
          data={nivoData}
          margin={{ top: 30, right: 160, bottom: 80, left: 100 }}
          xScale={{ type: 'linear', min: 'auto', max: 'auto' }}
          yScale={{ type: 'linear', min: 'auto', max: 'auto' }}
          blendMode="normal"
          axisTop={null}
          axisRight={null}
          axisBottom={{
            tickSize: 5,
            tickPadding: 8,
            tickRotation: 0,
            legend: xVariable,
            legendPosition: 'middle',
            legendOffset: 50,
            format: (value) => {
              // Formato más legible para números grandes
              if (Math.abs(value) >= 1000) {
                return `${(value / 1000).toFixed(1)}k`;
              }
              return value.toFixed(1);
            },
          }}
          axisLeft={{
            tickSize: 5,
            tickPadding: 8,
            tickRotation: 0,
            legend: yVariable,
            legendPosition: 'middle',
            legendOffset: -70,
            format: (value) => {
              if (Math.abs(value) >= 1000) {
                return `${(value / 1000).toFixed(1)}k`;
              }
              return value.toFixed(1);
            },
          }}
          colors={colorScheme}
          nodeSize={14}
          useMesh={true}
          enableGridX={true}
          enableGridY={true}
          gridXValues={5}
          gridYValues={5}
          legends={[
            {
              anchor: 'bottom-right',
              direction: 'column',
              justify: false,
              translateX: 140,
              translateY: 0,
              itemWidth: 120,
              itemHeight: 24,
              itemsSpacing: 8,
              symbolSize: 14,
              symbolShape: 'circle',
              itemTextColor: '#64748b',
              effects: [
                {
                  on: 'hover',
                  style: {
                    itemOpacity: 1,
                    itemTextColor: '#1e293b',
                  },
                },
              ],
            },
          ]}
          tooltip={({ node }) => {
            // Encontrar el label del cluster desde el id
            const clusterData = nivoData.find(d => d.id === node.serieId);
            const label = clusterData?.label ?? -1;
            const clusterInfo = getClusterInfo(label);
            return (
              <div className="bg-white px-4 py-3 shadow-xl rounded-lg border-2 border-slate-200 min-w-[200px]">
                <div className="flex items-center gap-2 mb-2">
                  <div 
                    className="w-4 h-4 rounded-full" 
                    style={{ backgroundColor: node.color }}
                  />
                  <strong className="text-slate-900 font-semibold">{node.serieId}</strong>
                </div>
                <div className="text-sm text-slate-700 space-y-1 border-t border-slate-100 pt-2 mt-2">
                  <div className="flex justify-between">
                    <span className="text-slate-600">{xVariable}:</span>
                    <span className="font-medium">{node.data.x.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600">{yVariable}:</span>
                    <span className="font-medium">{node.data.y.toFixed(2)}</span>
                  </div>
                  {clusterInfo && (
                    <>
                      <div className="flex justify-between pt-1 border-t border-slate-100 mt-1">
                        <span className="text-slate-600">Tamaño:</span>
                        <span className="font-medium">{clusterInfo.size} ({clusterInfo.percentage.toFixed(1)}%)</span>
                      </div>
                    </>
                  )}
                </div>
              </div>
            );
          }}
        />
      </div>
      
      {/* Info de variables mejorada */}
      <div className="mt-6 flex flex-wrap gap-6 items-center justify-between text-sm">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-slate-400 rounded-full"></div>
            <span className="text-slate-600">{data.data.length} puntos totales</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-teal-500 rounded-full"></div>
            <span className="text-slate-600">{stats.filter(s => s.label !== -1).length} clusters identificados</span>
          </div>
        </div>
        <div className="text-xs text-slate-500">
          💡 Cada color representa un segmento de clientes diferente según su nivel económico
        </div>
      </div>
    </motion.div>
  );
}

