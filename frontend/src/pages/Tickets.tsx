import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function Tickets() {
  const [tickets, setTickets] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.tickets.list()
      .then(res => setTickets(res.data.tickets?.slice(0, 20) || []))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">MAINTENANCE TICKETS</h2>
      <div className="mb-4 p-4 bg-yellow-900 bg-opacity-20 border border-[#F5B942] rounded">
        <strong>HUMAN APPROVAL REQUIRED</strong>
        <p className="text-sm text-[#7D8A94]">All tickets require explicit human review before action.</p>
      </div>
      {loading ? <div>Loading...</div> : (
        <div className="space-y-3">
          {tickets.map(t => (
            <div key={t.ticket_id} className="bg-[#0D1217] border border-[#202A33] rounded p-4">
              <div className="font-mono text-sm mb-2">{t.ticket_id}</div>
              <div className="text-sm">{t.issue}</div>
              <div className="flex gap-4 mt-2 text-xs text-[#7D8A94]">
                <span>Device {t.device_id}</span>
                <span>{t.priority}</span>
                <span className="text-[#F5B942]">PENDING APPROVAL</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
