import React, { useState } from 'react'
import { Database, Table, Key, ChevronDown, ChevronRight } from 'lucide-react'

export default function SchemaExplorer({ schema }) {
  const [expandedTables, setExpandedTables] = useState({})

  if (!schema || !schema.tables) {
    return (
      <div className="p-4 text-charcoal-400 text-xs text-center">
        Loading schema explorer...
      </div>
    )
  }

  const toggleTable = (tableName) => {
    setExpandedTables(prev => ({
      ...prev,
      [tableName]: !prev[tableName]
    }))
  }

  return (
    <div className="flex flex-col gap-1 overflow-y-auto max-h-[350px] pr-2">
      <div className="flex items-center gap-2 text-[11px] font-semibold text-charcoal-400 uppercase tracking-wider mb-2 px-1">
        <Database size={13} className="text-accent-500" />
        <span>Database Schema</span>
      </div>

      {schema.tables.map((t) => {
        const isExpanded = expandedTables[t.table_name]
        return (
          <div key={t.table_name} className="flex flex-col rounded-xl bg-cream-100 border border-cream-300 overflow-hidden mb-1.5 transition-shadow hover:shadow-sm">
            <button
              onClick={() => toggleTable(t.table_name)}
              className="flex items-center justify-between px-3 py-2.5 text-left text-[13px] font-medium hover:bg-cream-200 transition-colors"
            >
              <div className="flex items-center gap-2 text-charcoal-800">
                <Table size={14} className="text-charcoal-500" />
                <span>{t.table_name}</span>
              </div>
              {isExpanded ? <ChevronDown size={14} className="text-charcoal-400" /> : <ChevronRight size={14} className="text-charcoal-400" />}
            </button>

            {isExpanded && (
              <div className="px-3 pb-3 border-t border-cream-300 bg-white flex flex-col gap-1 text-[12px]">
                <div className="pt-2">
                  {t.columns.map((c) => (
                    <div key={c.name} className="flex items-center justify-between py-1 px-1 hover:bg-cream-50 rounded transition-colors">
                      <div className="flex items-center gap-1.5 text-charcoal-600">
                        {c.primary_key ? (
                          <Key size={10} className="text-accent-500" />
                        ) : (
                          <span className="w-2.5 h-2.5 inline-block" />
                        )}
                        <span>{c.name}</span>
                      </div>
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded-md bg-cream-100 text-charcoal-500">
                        {c.type.split('(')[0]}
                      </span>
                    </div>
                  ))}
                </div>

                {t.foreign_keys && t.foreign_keys.length > 0 && (
                  <div className="mt-2 pt-2 border-t border-cream-200 flex flex-col gap-1.5 text-[11px] text-charcoal-500">
                    <div className="font-semibold uppercase tracking-wider text-[10px] text-charcoal-400">Foreign Keys</div>
                    {t.foreign_keys.map((fk, idx) => (
                      <div key={idx} className="flex items-center gap-1.5 bg-cream-50 px-2 py-1 rounded">
                        <Key size={10} className="text-charcoal-400 shrink-0" />
                        <span className="truncate">
                          {fk.constrained_columns.join(', ')} ➔ {fk.referred_table}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
