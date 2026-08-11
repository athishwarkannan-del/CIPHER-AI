import React, { useEffect, useRef, useState } from 'react'
import mermaid from 'mermaid'

// Initialize Mermaid.js
mermaid.initialize({
  startOnLoad: false,
  theme: 'neutral', // Claude light style
  securityLevel: 'loose',
  fontFamily: 'Inter, system-ui, sans-serif'
})

export default function MermaidRenderer({ chartCode, id }) {
  const containerRef = useRef(null)
  const [svgHtml, setSvgHtml] = useState('')
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!chartCode) return

    const renderChart = async () => {
      try {
        setError(null)
        const uniqueId = `mermaid-${id || Math.floor(Math.random() * 1000000)}`
        // Render the Mermaid diagram
        const { svg } = await mermaid.render(uniqueId, chartCode)
        setSvgHtml(svg)
      } catch (err) {
        console.error("Mermaid Render Error:", err)
        setError("Failed to render diagram. Code format error.")
        // Reset mermaid internal state to prevent lockup
        try {
          const badElement = document.getElementById(`d${uniqueId}`)
          if (badElement) badElement.remove()
        } catch (e) {}
      }
    }

    renderChart()
  }, [chartCode, id])

  if (error) {
    return (
      <div className="p-4 rounded-xl border border-red-200 bg-red-50 text-red-600 text-[13px]">
        {error}
        <pre className="mt-2 text-[11px] opacity-75 overflow-auto max-h-40 font-mono">{chartCode}</pre>
      </div>
    )
  }

  return (
    <div 
      ref={containerRef}
      className="p-5 rounded-2xl bg-white border border-cream-400 shadow-sm flex justify-center items-center overflow-auto max-w-full"
      dangerouslySetInnerHTML={{ __html: svgHtml }}
    />
  )
}
