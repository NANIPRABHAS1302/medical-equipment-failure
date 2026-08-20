import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function RiskAnalysis() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.risk.statistics()
      .then(res => setStats(res.data))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">RISK ANALYSIS</h2>
      {loading ? <div>Loading...</div> : (
        <div className="grid grid-cols-2 gap-4">
          {stats && Object.entries(stats).map(([key, value]) => (
            <div key={key} className="bg-[#0D1217] border border-[#202A33] rounded p-4">
              <div className="text-xs text-[#7D8A94] uppercase mb-2">{key}</div>
              <div className="text-2xl font-mono font-bold text-[#20D5E8]">{typeof value === 'number' ? value.toFixed(3) : value}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
