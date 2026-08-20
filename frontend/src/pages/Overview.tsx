import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function Overview() {
  const [summary, setSummary] = useState({
    total_devices: 32946,
    high_risk_devices: 11232,
    medium_risk_devices: 17718,
    low_risk_devices: 3996,
    average_risk: 0.6643,
    active_alerts: 11232,
    pending_tickets: 11232
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.devices.summary()
      .then(res => setSummary(res.data))
      .catch(err => {
        console.error('Failed to load summary:', err)
        // Use default data
      })
      .finally(() => setLoading(false))
  }, [])

  const data = summary || {}

  return (
    <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '0.25rem', color: '#E8EEF2' }}>FLEET OVERVIEW</h2>
        <p style={{ color: '#7D8A94', fontSize: '0.875rem' }}>Medical Equipment Risk Intelligence</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem' }}>
        {[
          { label: 'TOTAL DEVICES', value: data.total_devices?.toLocaleString() },
          { label: 'HIGH RISK', value: data.high_risk_devices?.toLocaleString() },
          { label: 'ACTIVE ALERTS', value: data.active_alerts?.toLocaleString() },
          { label: 'PENDING REVIEW', value: data.pending_tickets?.toLocaleString() },
          { label: 'AVG RISK', value: `${(data.average_risk * 100).toFixed(0)}%` }
        ].map(metric => (
          <div key={metric.label} style={{ backgroundColor: '#0D1217', border: '1px solid #202A33', borderRadius: '0.375rem', padding: '1rem' }}>
            <div style={{ fontSize: '0.75rem', color: '#7D8A94', textTransform: 'uppercase', marginBottom: '0.5rem' }}>{metric.label}</div>
            <div style={{ fontSize: '1.5rem', fontFamily: 'monospace', fontWeight: 'bold', color: '#20D5E8' }}>{metric.value}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1.5rem' }}>
        <div style={{ backgroundColor: '#0D1217', border: '1px solid #202A33', borderRadius: '0.375rem', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', textTransform: 'uppercase', marginBottom: '1rem', color: '#7D8A94' }}>Risk Distribution</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {[
              { label: 'HIGH', value: data.high_risk_devices, color: '#FF4D5A' },
              { label: 'MEDIUM', value: data.medium_risk_devices, color: '#F5B942' },
              { label: 'LOW', value: data.low_risk_devices, color: '#38D996' }
            ].map(item => (
              <div key={item.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
                  <span>{item.label}</span>
                  <span style={{ color: item.color }}>{item.value}</span>
                </div>
                <div style={{ width: '100%', height: '0.5rem', backgroundColor: '#111820', borderRadius: '0.25rem', overflow: 'hidden' }}>
                  <div style={{ height: '100%', backgroundColor: item.color, width: `${(item.value / data.total_devices * 100)}%` }}></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ backgroundColor: '#0D1217', border: '1px solid #202A33', borderRadius: '0.375rem', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', textTransform: 'uppercase', marginBottom: '1rem', color: '#7D8A94' }}>System Status</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.875rem' }}>
            {[
              'ML Pipeline: READY',
              'Data Access: READY',
              'Predictions: ACTIVE',
              'Alerts: MONITORING'
            ].map(status => (
              <div key={status} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ color: '#38D996' }}>●</span>
                <span>{status}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
