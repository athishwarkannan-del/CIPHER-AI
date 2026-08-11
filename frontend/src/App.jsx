import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import {
  MessageSquare,
  Send,
  Sparkles,
  Database,
  History,
  ChevronDown,
  ChevronRight,
  Code,
  Table as TableIcon,
  RotateCcw,
  Eye,
  Download,
  PanelLeftClose,
  PanelLeft,
  Plus,
  Shield,
  BarChart3,
  GitFork,
  Mic,
  LayoutDashboard,
  Pin,
  X
} from 'lucide-react'

import SchemaExplorer from './components/SchemaExplorer'
import PlotlyRenderer from './components/PlotlyRenderer'
import MermaidRenderer from './components/MermaidRenderer'

const SUGGESTED_PROMPTS = [
  { text: "Show me the top 5 products by revenue", icon: "📊" },
  { text: "Monthly revenue trend for the last year", icon: "📈" },
  { text: "Which customers spent the most?", icon: "👥" },
  { text: "Draw the ER diagram for this database", icon: "🔗" },
  { text: "Show me how orders flow through the system", icon: "🔄" },
  { text: "What payment methods are most popular?", icon: "💳" }
]

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [schema, setSchema] = useState(null)
  const [queryHistory, setQueryHistory] = useState([])
  const [expandedSql, setExpandedSql] = useState({})
  const [sidebarOpen, setSidebarOpen] = useState(true)
  
  // Bonus Features State
  const [isListening, setIsListening] = useState(false)
  const [activeView, setActiveView] = useState('chat') // 'chat' or 'dashboard'
  const [pinnedCharts, setPinnedCharts] = useState([])

  const chatEndRef = useRef(null)
  const inputRef = useRef(null)
  const recognitionRef = useRef(null)

  // Initialize
  useEffect(() => { 
    fetchSchema() 
    
    // Load pinned charts from local storage
    const saved = localStorage.getItem('cipher_pinned_charts')
    if (saved) {
      try { setPinnedCharts(JSON.parse(saved)) } catch(e) {}
    }

    // Initialize Speech Recognition
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      recognitionRef.current = new SpeechRecognition()
      recognitionRef.current.continuous = false
      recognitionRef.current.interimResults = true

      recognitionRef.current.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map(result => result[0])
          .map(result => result.transcript)
          .join('')
        setInput(transcript)
      }

      recognitionRef.current.onerror = (event) => {
        console.error("Speech recognition error", event.error)
        setIsListening(false)
      }

      recognitionRef.current.onend = () => {
        setIsListening(false)
      }
    }
  }, [])

  useEffect(() => { 
    if (activeView === 'chat') {
      chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }) 
    }
  }, [messages, activeView])

  const fetchSchema = async () => {
    try {
      const res = await axios.get('/api/v1/schema')
      setSchema(res.data)
    } catch (err) {
      console.error("Failed to load schema:", err)
    }
  }

  const handleSend = async (text) => {
    const queryText = text || input
    if (!queryText.trim()) return

    if (activeView !== 'chat') setActiveView('chat')

    const userMsg = { role: 'user', content: queryText }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)
    setQueryHistory(prev => [queryText, ...prev.filter(q => q !== queryText)].slice(0, 15))

    try {
      const conversationHistory = messages.map(msg => ({
        role: msg.role === 'user' ? 'user' : 'assistant',
        content: msg.content
      }))

      const response = await axios.post('/api/v1/chat', {
        message: queryText,
        history: conversationHistory
      })

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.data.answer,
        sql: response.data.sql,
        sql_explanation: response.data.sql_explanation,
        data: response.data.data,
        chart: response.data.chart,
        diagram: response.data.diagram,
        insights: response.data.insights,
        tool_calls: response.data.tool_calls
      }])
    } catch (err) {
      const errorMsg = err.response?.data?.detail || "Something went wrong. Please check your connection."
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `I encountered an error: ${errorMsg}`,
        isError: true
      }])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const toggleMic = () => {
    if (isListening) {
      recognitionRef.current?.stop()
      setIsListening(false)
    } else {
      setInput('')
      recognitionRef.current?.start()
      setIsListening(true)
    }
  }

  const pinChart = (chartData, title) => {
    const newPin = { id: Date.now(), chart: chartData, title: title || "Pinned Chart" }
    const updated = [newPin, ...pinnedCharts]
    setPinnedCharts(updated)
    localStorage.setItem('cipher_pinned_charts', JSON.stringify(updated))
  }

  const unpinChart = (id) => {
    const updated = pinnedCharts.filter(p => p.id !== id)
    setPinnedCharts(updated)
    localStorage.setItem('cipher_pinned_charts', JSON.stringify(updated))
  }

  const toggleSql = (index) => {
    setExpandedSql(prev => ({ ...prev, [index]: !prev[index] }))
  }

  const exportToCSV = (dataset, filename = "cipher_ai_export.csv") => {
    if (!dataset?.rows?.length) return
    const headers = dataset.columns
    const csvRows = [headers.join(",")]
    for (const row of dataset.rows) {
      const values = headers.map(h => `"${('' + (row[h] ?? '')).replace(/"/g, '""')}"`)
      csvRows.push(values.join(","))
    }
    const blob = new Blob([csvRows.join("\n")], { type: 'text/csv;charset=utf-8;' })
    const link = document.createElement("a")
    const url = URL.createObjectURL(blob)
    link.setAttribute("href", url)
    link.setAttribute("download", filename)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const startNewChat = () => {
    setMessages([])
    setExpandedSql({})
    setActiveView('chat')
  }

  const isEmptyState = messages.length === 0

  return (
    <div className="flex h-screen w-screen bg-cream-200 text-charcoal-700 overflow-hidden font-sans">
      
      {/* ─── Sidebar ─── */}
      {sidebarOpen && (
        <aside className="w-[260px] border-r border-cream-400 bg-cream-100 flex flex-col shrink-0">
          
          {/* Sidebar Header */}
          <div className="h-14 px-4 flex items-center justify-between border-b border-cream-400">
            <button
              onClick={startNewChat}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium text-charcoal-700 hover:bg-cream-300/60 transition-colors"
            >
              <Plus size={16} />
              <span>New chat</span>
            </button>
            <button
              onClick={() => setSidebarOpen(false)}
              className="p-1.5 rounded-lg text-charcoal-400 hover:text-charcoal-700 hover:bg-cream-300/60 transition-colors"
            >
              <PanelLeftClose size={16} />
            </button>
          </div>

          {/* Views Toggle */}
          <div className="px-3 py-3 border-b border-cream-400 flex flex-col gap-1">
            <button
              onClick={() => setActiveView('chat')}
              className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium transition-colors ${activeView === 'chat' ? 'bg-white shadow-sm border border-cream-300 text-charcoal-900' : 'text-charcoal-600 hover:bg-cream-200'}`}
            >
              <MessageSquare size={16} className={activeView === 'chat' ? 'text-accent-500' : 'text-charcoal-400'} />
              <span>Chat Session</span>
            </button>
            <button
              onClick={() => setActiveView('dashboard')}
              className={`flex items-center justify-between px-3 py-2 rounded-lg text-[13px] font-medium transition-colors ${activeView === 'dashboard' ? 'bg-white shadow-sm border border-cream-300 text-charcoal-900' : 'text-charcoal-600 hover:bg-cream-200'}`}
            >
              <div className="flex items-center gap-2.5">
                <LayoutDashboard size={16} className={activeView === 'dashboard' ? 'text-accent-500' : 'text-charcoal-400'} />
                <span>Dashboard</span>
              </div>
              {pinnedCharts.length > 0 && (
                <span className="bg-cream-300 text-charcoal-700 text-[10px] px-1.5 py-0.5 rounded-full font-bold">
                  {pinnedCharts.length}
                </span>
              )}
            </button>
          </div>

          {/* Schema Explorer */}
          <div className="p-3 border-b border-cream-400">
            <SchemaExplorer schema={schema} />
          </div>

          {/* Query History */}
          <div className="flex-1 overflow-y-auto p-3">
            {queryHistory.length > 0 && (
              <div className="flex flex-col gap-1">
                <span className="text-[10px] font-semibold text-charcoal-400 uppercase tracking-wider px-2 mb-1">
                  Recent
                </span>
                {queryHistory.map((q, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSend(q)}
                    className="sidebar-item flex items-center gap-2 px-2 py-2 text-left text-[13px] text-charcoal-500 hover:text-charcoal-800 rounded-lg truncate"
                  >
                    <MessageSquare size={13} className="shrink-0 text-charcoal-300" />
                    <span className="truncate">{q}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Sidebar Footer */}
          <div className="p-3 border-t border-cream-400">
            <div className="flex items-center gap-2 px-2 py-1.5 text-[11px] text-charcoal-400">
              <Shield size={12} />
              <span>Read-only · Safe SELECT mode</span>
            </div>
          </div>
        </aside>
      )}

      {/* ─── Main Content Area ─── */}
      <main className="flex-1 flex flex-col bg-cream-50 overflow-hidden">
        
        {/* Header */}
        <header className="h-14 border-b border-cream-400 flex items-center justify-between px-5 bg-cream-50/80 backdrop-blur-sm shrink-0">
          <div className="flex items-center gap-3">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-1.5 rounded-lg text-charcoal-400 hover:text-charcoal-700 hover:bg-cream-300/60 transition-colors mr-1"
              >
                <PanelLeft size={16} />
              </button>
            )}
            <h1 className="font-serif text-lg font-semibold text-charcoal-900 tracking-tight">
              Cipher AI
            </h1>
            <span className="text-[11px] text-charcoal-400 font-medium hidden sm:inline">
              Mistral-powered database agent
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] px-2.5 py-1 rounded-full bg-cream-300 text-charcoal-500 font-medium">
              E-Commerce DB
            </span>
          </div>
        </header>

        {activeView === 'dashboard' ? (
          
          /* ─── Dashboard View ─── */
          <div className="flex-1 overflow-y-auto p-8">
            <div className="max-w-6xl mx-auto">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="font-serif text-3xl font-semibold text-charcoal-900 tracking-tight">Your Dashboard</h2>
                  <p className="text-charcoal-500 mt-1">Pinned charts and visualizations from your chat sessions.</p>
                </div>
              </div>

              {pinnedCharts.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-20 text-center bg-white rounded-2xl border border-cream-400 border-dashed">
                  <div className="w-16 h-16 rounded-full bg-cream-200 flex items-center justify-center mb-4">
                    <Pin size={24} className="text-charcoal-400" />
                  </div>
                  <h3 className="text-lg font-semibold text-charcoal-800 mb-1">No pinned charts yet</h3>
                  <p className="text-charcoal-500 text-sm max-w-sm">
                    Generate a chart in the chat session and click the pin icon to save it here.
                  </p>
                  <button 
                    onClick={() => setActiveView('chat')}
                    className="mt-6 px-4 py-2 bg-charcoal-900 text-white rounded-xl text-sm font-medium hover:bg-charcoal-800 transition-colors"
                  >
                    Go to Chat
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {pinnedCharts.map(pin => (
                    <div key={pin.id} className="bg-white border border-cream-400 rounded-2xl p-5 shadow-sm relative group">
                      <div className="flex items-center justify-between mb-4">
                        <h3 className="font-medium text-charcoal-800 line-clamp-1 pr-8">{pin.title}</h3>
                        <button 
                          onClick={() => unpinChart(pin.id)}
                          className="p-1.5 bg-cream-100 hover:bg-red-100 text-charcoal-400 hover:text-red-500 rounded-lg transition-colors"
                          title="Unpin"
                        >
                          <X size={14} />
                        </button>
                      </div>
                      <PlotlyRenderer spec={pin.chart} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
          
        ) : (

          /* ─── Chat View ─── */
          <div className="flex-1 overflow-y-auto flex flex-col">
            
            {isEmptyState ? (
              /* Empty State / Welcome */
              <div className="flex-1 flex flex-col items-center justify-center px-6 min-h-[400px]">
                <div className="max-w-2xl w-full flex flex-col items-center text-center">
                  <h2 className="font-serif text-4xl font-semibold text-charcoal-900 mb-3 tracking-tight">
                    What would you like to know?
                  </h2>
                  <p className="text-charcoal-400 text-[15px] mb-10 max-w-md leading-relaxed">
                    Ask questions about your database in plain language. I'll query, visualize, and explain the results.
                  </p>

                  <div className="grid grid-cols-2 gap-2.5 w-full max-w-lg">
                    {SUGGESTED_PROMPTS.map((prompt, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSend(prompt.text)}
                        className="flex items-start gap-3 p-3.5 text-left text-[13px] text-charcoal-600 hover:text-charcoal-800 rounded-xl bg-cream-100 hover:bg-cream-200 border border-cream-400 hover:border-cream-500 transition-all duration-150"
                      >
                        <span className="text-base mt-0.5 shrink-0">{prompt.icon}</span>
                        <span className="leading-snug">{prompt.text}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              /* Messages */
              <div className="flex-1 py-6">
                <div className="max-w-3xl mx-auto px-6 space-y-1">
                  
                  {messages.map((msg, index) => {
                    const isAssistant = msg.role === 'assistant'
                    return (
                      <div key={index} className="message-enter">
                        
                        {/* User Message */}
                        {!isAssistant && (
                          <div className="flex justify-end mb-5">
                            <div className="max-w-[80%] px-4 py-3 rounded-2xl rounded-tr-md bg-cream-300 text-charcoal-800 text-[14.5px] leading-relaxed">
                              {msg.content}
                            </div>
                          </div>
                        )}

                        {/* Assistant Message */}
                        {isAssistant && (
                          <div className="mb-6">
                            {/* Avatar + Name */}
                            <div className="flex items-center gap-2 mb-2">
                              <div className="w-6 h-6 rounded-full bg-accent-500 flex items-center justify-center">
                                <span className="text-white text-[10px] font-bold">C</span>
                              </div>
                              <span className="text-[13px] font-semibold text-charcoal-800">Cipher AI</span>
                            </div>

                            {/* Message Text */}
                            <div className="pl-8">
                              <div className="assistant-prose text-[14.5px] text-charcoal-700 leading-[1.7]">
                                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                                  {msg.content}
                                </ReactMarkdown>
                              </div>

                              {/* Tool Calls */}
                              {msg.tool_calls?.length > 0 && (
                                <div className="flex flex-wrap items-center gap-1.5 mt-3">
                                  {msg.tool_calls.map((t, idx) => (
                                    <span key={idx} className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full bg-cream-200 border border-cream-400 text-charcoal-500 font-medium">
                                      <span className={`w-1.5 h-1.5 rounded-full ${t.status === 'success' ? 'bg-green-500' : 'bg-red-400'}`} />
                                      {t.tool}()
                                    </span>
                                  ))}
                                </div>
                              )}

                              {/* Chart */}
                              {msg.chart?.plotly_spec && (
                                <div className="mt-4 relative group">
                                  <div className="absolute top-3 right-3 z-10 opacity-0 group-hover:opacity-100 transition-opacity">
                                    <button 
                                      onClick={() => pinChart(msg.chart, "Generated Chart")}
                                      className="flex items-center gap-1.5 px-2.5 py-1.5 bg-white border border-cream-400 rounded-lg shadow-sm text-[11px] font-medium text-charcoal-600 hover:text-charcoal-900 hover:bg-cream-50"
                                    >
                                      <Pin size={12} />
                                      <span>Pin to Dashboard</span>
                                    </button>
                                  </div>
                                  <PlotlyRenderer spec={msg.chart} />
                                </div>
                              )}

                              {/* Diagram */}
                              {msg.diagram?.mermaid_code && (
                                <div className="mt-4">
                                  <div className="text-xs text-charcoal-400 font-medium mb-2 flex items-center gap-1.5">
                                    <GitFork size={12} className="text-accent-500" />
                                    <span>{msg.diagram.title || "Generated Diagram"}</span>
                                  </div>
                                  <MermaidRenderer chartCode={msg.diagram.mermaid_code} id={index} />
                                </div>
                              )}

                              {/* Data Table */}
                              {msg.data?.rows?.length > 0 && (
                                <div className="mt-4 rounded-xl border border-cream-400 bg-cream-50 overflow-hidden">
                                  <div className="flex items-center justify-between px-4 py-2.5 bg-cream-100 border-b border-cream-400">
                                    <div className="flex items-center gap-2 text-[12px] font-semibold text-charcoal-600">
                                      <TableIcon size={13} className="text-accent-500" />
                                      <span>{msg.data.row_count} records</span>
                                    </div>
                                    <button
                                      onClick={() => exportToCSV(msg.data)}
                                      className="flex items-center gap-1 text-[11px] font-medium text-charcoal-500 hover:text-charcoal-800 px-2 py-1 rounded-md hover:bg-cream-200 transition-colors"
                                    >
                                      <Download size={11} />
                                      <span>CSV</span>
                                    </button>
                                  </div>
                                  <div className="overflow-x-auto max-h-64">
                                    <table className="w-full text-[12.5px] text-left">
                                      <thead className="bg-cream-100 text-charcoal-500 border-b border-cream-400 uppercase tracking-wider text-[10px]">
                                        <tr>
                                          {msg.data.columns.map(col => (
                                            <th key={col} className="px-4 py-2 font-semibold">{col}</th>
                                          ))}
                                        </tr>
                                      </thead>
                                      <tbody className="divide-y divide-cream-300 bg-white">
                                        {msg.data.rows.map((row, rIdx) => (
                                          <tr key={rIdx} className="hover:bg-cream-50 transition-colors">
                                            {msg.data.columns.map(col => (
                                              <td key={col} className="px-4 py-2 font-mono text-[11.5px] text-charcoal-600">
                                                {row[col] !== null ? String(row[col]) : <span className="text-charcoal-300 italic">null</span>}
                                              </td>
                                            ))}
                                          </tr>
                                        ))}
                                      </tbody>
                                    </table>
                                  </div>
                                </div>
                              )}

                              {/* SQL Drawer */}
                              {msg.sql && (
                                <div className="mt-3 rounded-xl border border-cream-400 bg-cream-50 overflow-hidden">
                                  <button
                                    onClick={() => toggleSql(index)}
                                    className="w-full flex items-center justify-between px-4 py-2.5 text-left hover:bg-cream-100 transition-colors"
                                  >
                                    <div className="flex items-center gap-2 text-[12px] font-semibold text-charcoal-600">
                                      <Code size={13} className="text-accent-500" />
                                      <span>View SQL</span>
                                    </div>
                                    {expandedSql[index] ? <ChevronDown size={14} className="text-charcoal-400" /> : <ChevronRight size={14} className="text-charcoal-400" />}
                                  </button>
                                  {expandedSql[index] && (
                                    <div className="px-4 pb-3 border-t border-cream-400 pt-3">
                                      <pre className="p-3 rounded-lg bg-charcoal-900 text-cream-200 text-[12px] font-mono overflow-x-auto leading-relaxed">
                                        {msg.sql}
                                      </pre>
                                      {msg.sql_explanation && (
                                        <p className="mt-2 text-[11.5px] text-charcoal-400 leading-relaxed">
                                          {msg.sql_explanation}
                                        </p>
                                      )}
                                    </div>
                                  )}
                                </div>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    )
                  })}

                  {/* Loading Indicator */}
                  {loading && (
                    <div className="message-enter mb-6">
                      <div className="flex items-center gap-2 mb-2">
                        <div className="w-6 h-6 rounded-full bg-accent-500 flex items-center justify-center">
                          <span className="text-white text-[10px] font-bold">C</span>
                        </div>
                        <span className="text-[13px] font-semibold text-charcoal-800">Cipher AI</span>
                      </div>
                      <div className="pl-8 flex items-center gap-1.5">
                        <div className="loading-dot w-2 h-2 rounded-full bg-charcoal-300"></div>
                        <div className="loading-dot w-2 h-2 rounded-full bg-charcoal-300"></div>
                        <div className="loading-dot w-2 h-2 rounded-full bg-charcoal-300"></div>
                      </div>
                    </div>
                  )}

                  <div ref={chatEndRef} />
                </div>
              </div>
            )}
            
            {/* ─── Input Bar ─── */}
            <div className="px-6 pb-5 pt-3 bg-cream-50 shrink-0">
              <div className="max-w-3xl mx-auto">
                <div className={`chat-input-wrapper flex items-center bg-white border rounded-2xl shadow-sm transition-all duration-200 ${isListening ? 'border-accent-400 shadow-accent-500/10' : 'border-cream-400 hover:shadow-md hover:border-cream-500'}`}>
                  <button
                    onClick={toggleMic}
                    className={`ml-2 p-2 rounded-xl transition-colors ${isListening ? 'text-accent-500 bg-accent-50 animate-pulse' : 'text-charcoal-400 hover:text-charcoal-700 hover:bg-cream-100'}`}
                    title={isListening ? 'Stop listening' : 'Use voice input'}
                  >
                    <Mic size={18} />
                  </button>
                  <input
                    ref={inputRef}
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyPress}
                    disabled={loading}
                    placeholder={isListening ? "Listening..." : "Ask anything about your database..."}
                    className="flex-1 bg-transparent text-[14.5px] text-charcoal-800 placeholder-charcoal-300 py-3.5 pl-3 pr-3 rounded-2xl focus:outline-none"
                  />
                  <button
                    onClick={() => handleSend()}
                    disabled={loading || !input.trim()}
                    className="m-1.5 p-2 rounded-xl bg-charcoal-900 hover:bg-charcoal-800 disabled:bg-cream-300 text-white disabled:text-charcoal-400 transition-colors shrink-0"
                  >
                    <Send size={16} />
                  </button>
                </div>
                <p className="text-center text-[10.5px] text-charcoal-300 mt-2.5">
                  Cipher AI connects to your E-Commerce SQLite database. Responses are AI-generated.
                </p>
              </div>
            </div>
            
          </div>
        )}
      </main>
    </div>
  )
}
