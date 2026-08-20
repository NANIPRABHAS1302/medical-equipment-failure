import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function Audit() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.audit.list()
      .then(res => setEvents(res.data.events?.slice(0, 30) || []))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">AUDIT TRAIL</h2>
      {loading ? <div>Loading...</div> : (
        <div className="space-y-2">
          {events.map((e, i) => (
            <div key={i} className="bg-[#0D1217] border border-[#202A33] rounded p-3 text-sm font-mono">
              <div className="text-[#20D5E8]">{e.timestamp}</div>
              <div className="text-[#7D8A94]">{e.action} (ID: {e.event_id})</div>
              {e.details && <div className="text-xs mt-1">{e.details}</div>}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
