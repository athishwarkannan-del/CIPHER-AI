import React from 'react'
import Plot from 'react-plotly.js'

export default function PlotlyRenderer({ spec }) {
  if (!spec || !spec.plotly_spec) {
    return (
      <div className="p-4 text-charcoal-400 text-sm text-center">
        No chart specification found.
      </div>
    )
  }

  const { data, layout } = spec.plotly_spec

  // Enrich layout for high premium light/warm theme look
  const warmLayout = {
    ...layout,
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    font: {
      family: 'Inter, system-ui, sans-serif',
      color: '#3D3A36'
    },
    colorway: ['#C4704B', '#3D3A36', '#9C968C', '#E8A77E', '#6B6560'],
    xaxis: {
      ...layout.xaxis,
      gridcolor: '#E0DBD3',
      zerolinecolor: '#D4CFC5',
      tickcolor: '#9C968C',
      title: {
        ...layout.xaxis?.title,
        font: { color: '#6B6560', size: 12 }
      }
    },
    yaxis: {
      ...layout.yaxis,
      gridcolor: '#E0DBD3',
      zerolinecolor: '#D4CFC5',
      tickcolor: '#9C968C',
      title: {
        ...layout.yaxis?.title,
        font: { color: '#6B6560', size: 12 }
      }
    },
    legend: {
      ...layout.legend,
      font: { color: '#6B6560', size: 11 }
    }
  }

  return (
    <div className="w-full rounded-2xl bg-white border border-cream-400 shadow-sm p-5 overflow-hidden flex justify-center items-center">
      <Plot
        data={data}
        layout={warmLayout}
        useResizeHandler={true}
        className="w-full"
        style={{ width: "100%", height: "100%", minHeight: "350px" }}
        config={{ displayModeBar: false, responsive: true }}
      />
    </div>
  )
}
