import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function Alerts() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.alerts.list()
      .then(res => setAlerts(res.data.alerts?.slice(0, 20) || []))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">ALERT CONSOLE</h2>
      {loading ? <div>Loading...</div> : (
        <div className="space-y-2">
          {alerts.map(a => (
            <div key={a.alert_id} className="bg-[#0D1217] border border-[#202A33] rounded p-4 flex items-center gap-4">
              <span className="text-[#FF4D5A]">●</span>
              <span className="font-mono">{a.alert_id}</span>
              <span>Device {a.device_id}</span>
              <span className="ml-auto">{(a.risk_score * 100).toFixed(0)}%</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
