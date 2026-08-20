import React, { useState, useEffect } from 'react'
import { apiClient } from './lib/api'

type Page = 'command' | 'devices' | 'operations' | 'ai'
type OperationsTab = 'alerts' | 'tickets' | 'audit'

interface Device {
  device_id: number
  device_type: string
  manufacturer: string
  country: string
  risk_class: string
  risk_score: number
  priority: string
  usage_hours?: number
  temperature?: number
  vibration?: number
  error_code_count?: number
  service_age_days?: number
  recall_history_count?: number
}

interface Alert {
  alert_id: string
  device_id: number
  risk_score: number
  priority: string
  alert_type: string
  status: string
  timestamp: string
}

interface Ticket {
  ticket_id: string
  device_id: number
  risk_score: number
  priority: string
  issue: string
  recommended_action: string
  requires_human_approval: boolean
  status: string
  timestamp: string
}

interface AuditEvent {
  timestamp: string
  event_id: string
  device_id: string
  actor: string
  action: string
  priority: string
  details: string
}

function CommandCenter() {
  const [summary, setSummary] = useState<any>(null)
  const [topDevices, setTopDevices] = useState<Device[]>([])
  const [recentEvents, setRecentEvents] = useState<AuditEvent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadData = async () => {
      setLoading(true)
      setError(null)

      const summaryRes = await apiClient.devices.summary()
      if (!summaryRes.success) {
        setError(summaryRes.error)
        setLoading(false)
        return
      }
      setSummary(summaryRes)

      // Get top 5 HIGH-risk devices sorted by risk_score descending
      const devicesRes = await apiClient.devices.list(1, 5, { priority: 'HIGH' })
      if (devicesRes.success) {
        setTopDevices(devicesRes.devices)
      }

      const auditRes = await apiClient.audit.list(1, 5)
      if (auditRes.success) {
        setRecentEvents(auditRes.events.slice(0, 5))
      }

      setLoading(false)
    }

    loadData()
  }, [])

  if (loading) return <div style={{ padding: '2rem', color: '#8B98A5' }}>Loading fleet data...</div>
  if (error) return <div style={{ padding: '2rem', color: '#D96565' }}>Error: {error}</div>
  if (!summary) return <div style={{ padding: '2rem', color: '#8B98A5' }}>No data available</div>

  return (
    <div style={{ padding: '2rem' }}>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.75rem', fontWeight: 'bold', margin: 0, color: '#E8EDF2' }}>KALMAN</h1>
        <p style={{ fontSize: '0.875rem', color: '#8B98A5', margin: 0, marginTop: '0.25rem' }}>MEDICAL EQUIPMENT SAFETY INTELLIGENCE</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
        {[
          { label: 'DEVICES', value: summary.total_devices?.toLocaleString() },
          { label: 'HIGH RISK', value: summary.high_risk_devices?.toLocaleString() },
          { label: 'ACTIVE ALERTS', value: summary.active_alerts?.toLocaleString() },
          { label: 'PENDING REVIEW', value: summary.pending_tickets?.toLocaleString() },
          { label: 'MEAN RISK', value: `${(summary.average_risk * 100).toFixed(0)}%` }
        ].map(metric => (
          <div key={metric.label} style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1rem' }}>
            <div style={{ fontSize: '0.7rem', color: '#8B98A5', textTransform: 'uppercase', marginBottom: '0.5rem', letterSpacing: '0.05em' }}>{metric.label}</div>
            <div style={{ fontSize: '1.5rem', fontFamily: 'monospace', fontWeight: 'bold', color: '#6FA8DC' }}>{metric.value}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>RISK DISTRIBUTION</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {[
              { label: 'HIGH', value: summary.high_risk_devices, color: '#D96565', percent: (summary.high_risk_devices / summary.total_devices * 100) },
              { label: 'MEDIUM', value: summary.medium_risk_devices, color: '#E4A853', percent: (summary.medium_risk_devices / summary.total_devices * 100) },
              { label: 'LOW', value: summary.low_risk_devices, color: '#56C596', percent: (summary.low_risk_devices / summary.total_devices * 100) }
            ].map(item => (
              <div key={item.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', marginBottom: '0.5rem' }}>
                  <span style={{ color: '#E8EDF2' }}>{item.label}</span>
                  <span style={{ color: item.color, fontFamily: 'monospace' }}>{item.value} ({item.percent.toFixed(0)}%)</span>
                </div>
                <div style={{ width: '100%', height: '0.375rem', backgroundColor: '#0B1016', borderRadius: '0.25rem', overflow: 'hidden' }}>
                  <div style={{ height: '100%', backgroundColor: item.color, width: `${item.percent}%` }}></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>HIGH RISK DEVICES</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.875rem' }}>
            {topDevices.length === 0 ? (
              <div style={{ color: '#8B98A5' }}>No devices found</div>
            ) : (
              topDevices.map(device => (
                <div key={device.device_id} style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '0.75rem', borderBottom: '1px solid #27323D' }}>
                  <span style={{ fontFamily: 'monospace', color: '#6FA8DC' }}>{device.device_id}</span>
                  <span style={{ color: '#E8EDF2' }}>{device.manufacturer.substring(0, 20)}</span>
                  <span style={{ fontFamily: 'monospace', color: device.risk_score > 0.8 ? '#D96565' : '#E4A853' }}>{(device.risk_score * 100).toFixed(1)}%</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      <div style={{ marginTop: '2rem', backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1.5rem' }}>
        <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>RECENT SYSTEM ACTIVITY</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.875rem' }}>
          {recentEvents.length === 0 ? (
            <div style={{ color: '#8B98A5' }}>No events</div>
          ) : (
            recentEvents.map(event => (
              <div key={event.event_id} style={{ display: 'flex', gap: '1rem', paddingBottom: '0.75rem', borderBottom: '1px solid #27323D' }}>
                <span style={{ color: '#6FA8DC', fontFamily: 'monospace', minWidth: '120px' }}>{event.timestamp.split('T')[1].substring(0, 8)}</span>
                <span style={{ color: '#E8EDF2' }}>{event.action}</span>
                <span style={{ color: '#8B98A5' }}>{event.details.substring(0, 40)}</span>
              </div>
            ))
          )}
        </div>
      </div>

      <div style={{ marginTop: '2rem', fontSize: '0.75rem', color: '#8B98A5', textAlign: 'center' }}>
        KALMAN • Decision Support Prototype • Synthetic telemetry used in this demonstration
      </div>
    </div>
  )
}

function DeviceExplorer() {
  const [devices, setDevices] = useState<Device[]>([])
  const [selectedDevice, setSelectedDevice] = useState<Device | null>(null)
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)

  const pageSize = 20

  useEffect(() => {
    const loadDevices = async () => {
      setLoading(true)
      setError(null)
      const res = await apiClient.devices.list(page, pageSize, search ? { search } : {})
      if (res.success) {
        setDevices(res.devices)
        setTotal(res.total)
        setSelectedDevice(null)
      } else {
        setError(res.error)
      }
      setLoading(false)
    }

    loadDevices()
  }, [page, search])

  const handleDeviceClick = async (device: Device) => {
    console.log('🔍 Device clicked:', device.device_id)
    setDetailLoading(true)
    setError(null)
    try {
      console.log('📡 Fetching device details...')
      const res = await apiClient.devices.get(device.device_id)
      console.log('✅ Device detail response:', res)

      if (res.success !== false) {
        console.log('📦 Creating fullDevice object with:', {
          usage_hours: res.usage_hours,
          temperature: res.temperature,
          vibration: res.vibration
        })
        const fullDevice: Device = {
          device_id: res.device_id,
          device_type: res.device_type,
          manufacturer: res.manufacturer,
          country: res.country,
          risk_class: res.risk_class,
          risk_score: res.risk_score,
          priority: res.priority,
          usage_hours: res.usage_hours,
          temperature: res.temperature,
          vibration: res.vibration,
          error_code_count: res.error_code_count,
          service_age_days: res.service_age_days,
          recall_history_count: res.recall_history_count
        }
        console.log('💾 Setting selectedDevice:', fullDevice)
        setSelectedDevice(fullDevice)
      } else {
        console.log('❌ API returned error:', res.error)
        setError(res.error || 'Failed to load device')
        setSelectedDevice(device)
      }
    } catch (err) {
      console.error('💥 Error loading device:', err)
      setError('Error loading device details')
      setSelectedDevice(device)
    }
    setDetailLoading(false)
  }

  if (selectedDevice) {
    return (
      <div style={{ padding: '2rem' }}>
        <button onClick={() => setSelectedDevice(null)} style={{ backgroundColor: 'transparent', border: 'none', color: '#6FA8DC', cursor: 'pointer', fontSize: '0.875rem', marginBottom: '1rem' }}>← Back to list</button>

        {detailLoading && <div style={{ color: '#8B98A5' }}>Loading device details...</div>}

        {!detailLoading && (
          <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '2rem' }}>
            <div style={{ marginBottom: '2rem' }}>
              <h2 style={{ fontSize: '1.5rem', margin: 0, marginBottom: '0.5rem', color: '#E8EDF2' }}>DEVICE {selectedDevice.device_id}</h2>
              <p style={{ margin: 0, color: '#8B98A5', fontSize: '0.875rem' }}>{selectedDevice.manufacturer}</p>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
              <div>
                <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>PREDICTED RISK</h3>
                <div style={{ fontSize: '2.5rem', fontFamily: 'monospace', fontWeight: 'bold', color: selectedDevice.risk_score > 0.8 ? '#D96565' : '#E4A853', marginBottom: '1rem' }}>
                  {(selectedDevice.risk_score * 100).toFixed(1)}%
                </div>
                <div style={{ fontSize: '0.875rem', color: '#E8EDF2', marginBottom: '2rem' }}>Priority: <span style={{ fontWeight: 'bold' }}>{selectedDevice.priority}</span></div>

                <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>SIMULATED TELEMETRY</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.875rem' }}>
                  <div><span style={{ color: '#8B98A5' }}>Usage Hours:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.usage_hours ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.usage_hours !== undefined && selectedDevice.usage_hours !== null ? (selectedDevice.usage_hours).toFixed(0) : 'N/A'}</span></div>
                  <div><span style={{ color: '#8B98A5' }}>Temperature:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.temperature ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.temperature !== undefined && selectedDevice.temperature !== null ? (selectedDevice.temperature).toFixed(1) : 'N/A'}°C</span></div>
                  <div><span style={{ color: '#8B98A5' }}>Vibration:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.vibration ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.vibration !== undefined && selectedDevice.vibration !== null ? (selectedDevice.vibration).toFixed(2) : 'N/A'}</span></div>
                  <div><span style={{ color: '#8B98A5' }}>Error Codes:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.error_code_count ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.error_code_count !== undefined && selectedDevice.error_code_count !== null ? selectedDevice.error_code_count : 'N/A'}</span></div>
                  <div><span style={{ color: '#8B98A5' }}>Service Age:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.service_age_days ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.service_age_days !== undefined && selectedDevice.service_age_days !== null ? selectedDevice.service_age_days : 'N/A'} days</span></div>
                  <div><span style={{ color: '#8B98A5' }}>Recalls:</span> <span style={{ fontFamily: 'monospace', color: selectedDevice.recall_history_count ? '#E8EDF2' : '#8B98A5' }}>{selectedDevice.recall_history_count !== undefined && selectedDevice.recall_history_count !== null ? selectedDevice.recall_history_count : 'N/A'}</span></div>
                </div>
              </div>

              <div>
                <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>MODEL EXPLANATION</h3>
                <div style={{ color: '#E8EDF2', fontSize: '0.875rem', marginBottom: '2rem', lineHeight: '1.6' }}>
                  <div style={{ marginBottom: '0.75rem' }}>
                    <strong>Risk Score:</strong> {selectedDevice.risk_score ? (selectedDevice.risk_score * 100).toFixed(1) : 'N/A'}% ({selectedDevice.priority || 'N/A'})
                  </div>
                  <div style={{ marginBottom: '0.75rem' }}>
                    <strong>Top Contributing Factors:</strong>
                  </div>
                  <ul style={{ margin: '0.5rem 0 0 1rem', paddingLeft: '1rem', listStyleType: 'disc' }}>
                    <li>Error codes: {selectedDevice.error_code_count !== undefined ? selectedDevice.error_code_count : 'N/A'}</li>
                    <li>Usage hours: {selectedDevice.usage_hours !== undefined ? selectedDevice.usage_hours.toFixed(0) : 'N/A'}</li>
                    <li>Temperature: {selectedDevice.temperature !== undefined ? selectedDevice.temperature.toFixed(1) : 'N/A'}°C</li>
                    <li>Service age: {selectedDevice.service_age_days !== undefined ? selectedDevice.service_age_days : 'N/A'} days</li>
                    <li>Vibration: {selectedDevice.vibration !== undefined ? selectedDevice.vibration.toFixed(2) : 'N/A'}</li>
                    <li>Recall history: {selectedDevice.recall_history_count !== undefined ? selectedDevice.recall_history_count : 'N/A'}</li>
                  </ul>
                </div>

                <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>RECOMMENDED ACTION</h3>
                <p style={{ color: '#E8EDF2', fontSize: '0.875rem', marginBottom: '2rem', lineHeight: '1.6' }}>
                  {selectedDevice.risk_score > 0.8
                    ? 'URGENT: Immediate inspection required. Device shows critical failure indicators. Review all error codes and service history urgently. Consider immediate maintenance or replacement.'
                    : selectedDevice.risk_score > 0.6
                    ? 'Schedule preventive maintenance soon. Device shows elevated risk indicators. Review maintenance logs and plan service within 2-4 weeks.'
                    : 'Continue monitoring. Device is within acceptable risk parameters. Perform routine maintenance per manufacturer guidelines.'}
                </p>

                <h3 style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', margin: 0, marginBottom: '1rem', letterSpacing: '0.05em' }}>HUMAN REVIEW</h3>
                <div style={{ color: '#56C596', fontSize: '0.875rem', fontWeight: 'bold' }}>✓ Required - All devices require human approval before action</div>
              </div>
            </div>
          </div>
        )}
      </div>
    )
  }

  return (
    <div style={{ padding: '2rem' }}>
      <h2 style={{ fontSize: '1.5rem', margin: 0, marginBottom: '1.5rem', color: '#E8EDF2' }}>DEVICE EXPLORER</h2>

      <div style={{ marginBottom: '1.5rem' }}>
        <input
          type="text"
          placeholder="Search device ID or manufacturer..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          style={{
            width: '100%',
            padding: '0.75rem 1rem',
            backgroundColor: '#151E27',
            border: '1px solid #27323D',
            borderRadius: '0.5rem',
            color: '#E8EDF2',
            fontSize: '0.875rem'
          }}
        />
      </div>

      {error && <div style={{ color: '#D96565', marginBottom: '1rem' }}>Error: {error}</div>}
      {loading && <div style={{ color: '#8B98A5' }}>Loading devices...</div>}

      {!loading && devices.length > 0 && (
        <>
          <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', overflow: 'hidden' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid #27323D', backgroundColor: '#151E27' }}>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>ID</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>TYPE</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>MANUFACTURER</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>RISK</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>PRIORITY</th>
                </tr>
              </thead>
              <tbody>
                {devices.map(device => (
                  <tr
                    key={device.device_id}
                    onClick={() => handleDeviceClick(device)}
                    style={{
                      borderBottom: '1px solid #27323D',
                      cursor: 'pointer',
                      transition: 'background-color 0.2s'
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#151E27'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                  >
                    <td style={{ padding: '1rem', fontFamily: 'monospace', color: '#6FA8DC', fontSize: '0.875rem' }}>{device.device_id}</td>
                    <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{device.device_type.substring(0, 30)}</td>
                    <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{device.manufacturer.substring(0, 25)}</td>
                    <td style={{ padding: '1rem', fontFamily: 'monospace', color: device.risk_score > 0.8 ? '#D96565' : '#E4A853', fontSize: '0.875rem' }}>{(device.risk_score * 100).toFixed(1)}%</td>
                    <td style={{ padding: '1rem', fontWeight: 'bold', color: device.priority === 'HIGH' ? '#D96565' : '#E4A853', fontSize: '0.875rem' }}>{device.priority}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div style={{ marginTop: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.875rem', color: '#8B98A5' }}>
            <span>Showing {devices.length} of {total} devices</span>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                style={{ padding: '0.5rem 1rem', backgroundColor: page === 1 ? '#27323D' : '#151E27', border: '1px solid #27323D', borderRadius: '0.25rem', color: '#E8EDF2', cursor: page === 1 ? 'default' : 'pointer' }}
              >
                Previous
              </button>
              <span style={{ padding: '0.5rem 1rem' }}>Page {page}</span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={page * pageSize >= total}
                style={{ padding: '0.5rem 1rem', backgroundColor: page * pageSize >= total ? '#27323D' : '#151E27', border: '1px solid #27323D', borderRadius: '0.25rem', color: '#E8EDF2', cursor: page * pageSize >= total ? 'default' : 'pointer' }}
              >
                Next
              </button>
            </div>
          </div>
        </>
      )}

      {!loading && devices.length === 0 && <div style={{ color: '#8B98A5' }}>No devices found</div>}
    </div>
  )
}

function Operations() {
  const [tab, setTab] = useState<OperationsTab>('alerts')
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [events, setEvents] = useState<AuditEvent[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [alertPage, setAlertPage] = useState(1)
  const [ticketPage, setTicketPage] = useState(1)
  const [eventPage, setEventPage] = useState(1)

  useEffect(() => {
    const loadData = async () => {
      setLoading(true)
      setError(null)

      if (tab === 'alerts') {
        const res = await apiClient.alerts.list(alertPage, 20)
        if (res.success) {
          setAlerts(res.alerts)
        } else {
          setError(res.error)
        }
      } else if (tab === 'tickets') {
        const res = await apiClient.tickets.list(ticketPage, 20)
        if (res.success) {
          setTickets(res.tickets)
        } else {
          setError(res.error)
        }
      } else {
        const res = await apiClient.audit.list(eventPage, 20)
        if (res.success) {
          setEvents(res.events)
        } else {
          setError(res.error)
        }
      }

      setLoading(false)
    }

    loadData()
  }, [tab, alertPage, ticketPage, eventPage])

  return (
    <div style={{ padding: '2rem' }}>
      <h2 style={{ fontSize: '1.5rem', margin: 0, marginBottom: '1.5rem', color: '#E8EDF2' }}>OPERATIONS</h2>

      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', borderBottom: '1px solid #27323D' }}>
        {(['alerts', 'tickets', 'audit'] as const).map(t => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              padding: '0.75rem 1.5rem',
              backgroundColor: 'transparent',
              border: 'none',
              borderBottom: tab === t ? '2px solid #6FA8DC' : 'none',
              color: tab === t ? '#E8EDF2' : '#8B98A5',
              cursor: 'pointer',
              fontSize: '0.875rem',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              transition: 'all 0.2s'
            }}
          >
            {t === 'alerts' ? `ALERTS` : t === 'tickets' ? `TICKETS` : `AUDIT`}
          </button>
        ))}
      </div>

      {error && <div style={{ color: '#D96565', marginBottom: '1rem' }}>Error: {error}</div>}
      {loading && <div style={{ color: '#8B98A5' }}>Loading {tab}...</div>}

      {!loading && tab === 'alerts' && alerts.length > 0 && (
        <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', overflow: 'hidden' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid #27323D', backgroundColor: '#151E27' }}>
                <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>ALERT ID</th>
                <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>DEVICE</th>
                <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>RISK</th>
                <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>TYPE</th>
                <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>TIME</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map(alert => (
                <tr key={alert.alert_id} style={{ borderBottom: '1px solid #27323D' }}>
                  <td style={{ padding: '1rem', fontFamily: 'monospace', color: '#6FA8DC', fontSize: '0.875rem' }}>{alert.alert_id}</td>
                  <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{alert.device_id}</td>
                  <td style={{ padding: '1rem', fontFamily: 'monospace', color: alert.risk_score > 0.8 ? '#D96565' : '#E4A853', fontSize: '0.875rem' }}>{(alert.risk_score * 100).toFixed(1)}%</td>
                  <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{alert.alert_type}</td>
                  <td style={{ padding: '1rem', color: '#8B98A5', fontSize: '0.75rem' }}>{alert.timestamp.split('T')[1].substring(0, 8)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {!loading && tab === 'tickets' && tickets.length > 0 && (
        <>
          <div style={{ backgroundColor: '#D96565', color: '#FFFFFF', padding: '1rem', borderRadius: '0.5rem', marginBottom: '1.5rem', fontSize: '0.875rem', fontWeight: 'bold' }}>
            HUMAN APPROVAL REQUIRED - All {tickets.length} tickets require human review before action
          </div>

          <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', overflow: 'hidden' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid #27323D', backgroundColor: '#151E27' }}>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>TICKET ID</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>DEVICE</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>ISSUE</th>
                  <th style={{ padding: '1rem', textAlign: 'left', fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>STATUS</th>
                </tr>
              </thead>
              <tbody>
                {tickets.map(ticket => (
                  <tr key={ticket.ticket_id} style={{ borderBottom: '1px solid #27323D' }}>
                    <td style={{ padding: '1rem', fontFamily: 'monospace', color: '#6FA8DC', fontSize: '0.875rem' }}>{ticket.ticket_id}</td>
                    <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{ticket.device_id}</td>
                    <td style={{ padding: '1rem', color: '#E8EDF2', fontSize: '0.875rem' }}>{ticket.issue}</td>
                    <td style={{ padding: '1rem', color: '#E4A853', fontSize: '0.875rem', fontWeight: 'bold' }}>PENDING REVIEW</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      {!loading && tab === 'audit' && events.length > 0 && (
        <div style={{ backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1.5rem' }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {events.map(event => (
              <div key={event.event_id} style={{ paddingBottom: '1rem', borderBottom: '1px solid #27323D' }}>
                <div style={{ display: 'flex', gap: '2rem', marginBottom: '0.5rem' }}>
                  <span style={{ color: '#6FA8DC', fontFamily: 'monospace', minWidth: '150px', fontSize: '0.875rem' }}>{event.timestamp}</span>
                  <span style={{ color: '#E8EDF2', fontWeight: 'bold', fontSize: '0.875rem' }}>{event.action}</span>
                </div>
                <div style={{ color: '#8B98A5', fontSize: '0.875rem' }}>{event.details}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {!loading && ((tab === 'alerts' && alerts.length === 0) || (tab === 'tickets' && tickets.length === 0) || (tab === 'audit' && events.length === 0)) && (
        <div style={{ color: '#8B98A5' }}>No {tab} found</div>
      )}
    </div>
  )
}

function AIAssistant() {
  const [deviceIdInput, setDeviceIdInput] = useState<string>('13038')
  const [deviceId, setDeviceId] = useState<number>(13038)
  const [device, setDevice] = useState<Device | null>(null)
  const [messages, setMessages] = useState<{ role: 'user' | 'assistant', content: string }[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [deviceError, setDeviceError] = useState<string | null>(null)

  useEffect(() => {
    const loadDevice = async () => {
      setLoading(true)
      setDeviceError(null)
      const res = await apiClient.devices.get(deviceId)
      if (res.success) {
        setDevice(res)
        setMessages([])
        setError(null)
      } else {
        setDeviceError(res.error || 'Device not found')
        setDevice(null)
      }
      setLoading(false)
    }

    loadDevice()
  }, [deviceId])

  const handleSelectDevice = () => {
    const parsed = parseInt(deviceIdInput)
    if (!isNaN(parsed) && parsed > 0) {
      setDeviceId(parsed)
    } else {
      setDeviceError('Invalid device ID')
    }
  }

  const sendMessage = async (prompt: string) => {
    if (!device || !prompt.trim()) return

    setMessages(prev => [...prev, { role: 'user', content: prompt }])
    setInput('')
    setLoading(true)
    setError(null)

    const res = await apiClient.ai.chat(device.device_id, prompt)
    if (res.success) {
      setMessages(prev => [...prev, { role: 'assistant', content: res.response }])
    } else {
      setError(res.error)
    }
    setLoading(false)
  }

  const suggestedPrompts = [
    'Why is this device high risk?',
    'What are the main risk drivers?',
    'Why was a ticket created?',
    'What should a human reviewer inspect?'
  ]

  return (
    <div style={{ padding: '2rem', display: 'flex', flexDirection: 'column', height: 'calc(100vh - 140px)' }}>
      <h2 style={{ fontSize: '1.5rem', margin: 0, marginBottom: '1.5rem', color: '#E8EDF2' }}>KALMAN AI - DEVICE INTELLIGENCE</h2>

      <div style={{ marginBottom: '1.5rem', backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1rem' }}>
        <div style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', marginBottom: '0.75rem', letterSpacing: '0.05em' }}>SELECT DEVICE TO ANALYZE</div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <input
            type="text"
            value={deviceIdInput}
            onChange={(e) => setDeviceIdInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSelectDevice()}
            placeholder="Enter device ID (e.g., 13038)"
            style={{
              flex: 1,
              padding: '0.75rem 1rem',
              backgroundColor: '#151E27',
              border: '1px solid #27323D',
              borderRadius: '0.375rem',
              color: '#E8EDF2',
              fontSize: '0.875rem'
            }}
          />
          <button
            onClick={handleSelectDevice}
            disabled={loading}
            style={{
              padding: '0.75rem 1.5rem',
              backgroundColor: loading ? '#27323D' : '#6FA8DC',
              border: 'none',
              borderRadius: '0.375rem',
              color: loading ? '#8B98A5' : '#0B1016',
              cursor: loading ? 'default' : 'pointer',
              fontWeight: 'bold',
              fontSize: '0.875rem',
              transition: 'all 0.2s'
            }}
          >
            LOAD
          </button>
        </div>
        {deviceError && <div style={{ color: '#D96565', fontSize: '0.875rem', marginTop: '0.75rem' }}>Error: {deviceError}</div>}
      </div>

      {loading && !device && <div style={{ color: '#8B98A5' }}>Loading device...</div>}

      {device && (
        <>
          <div style={{ marginBottom: '1.5rem', backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1rem' }}>
            <div style={{ fontSize: '0.875rem', color: '#8B98A5', textTransform: 'uppercase', marginBottom: '0.5rem', letterSpacing: '0.05em' }}>SELECTED DEVICE</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: '#6FA8DC', marginBottom: '0.5rem', fontFamily: 'monospace' }}>Device {device.device_id}</div>
            <div style={{ display: 'flex', gap: '2rem', fontSize: '0.875rem', flexWrap: 'wrap' }}>
              <div><span style={{ color: '#8B98A5' }}>Risk:</span> <span style={{ color: device.risk_score > 0.8 ? '#D96565' : '#E4A853', fontFamily: 'monospace', fontWeight: 'bold' }}>{(device.risk_score * 100).toFixed(1)}%</span></div>
              <div><span style={{ color: '#8B98A5' }}>Priority:</span> <span style={{ fontWeight: 'bold' }}>{device.priority}</span></div>
              <div><span style={{ color: '#8B98A5' }}>Manufacturer:</span> <span>{device.manufacturer.substring(0, 25)}</span></div>
            </div>
          </div>

          {messages.length === 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <div style={{ fontSize: '0.875rem', color: '#8B98A5', marginBottom: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>SUGGESTED QUESTIONS</div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem' }}>
                {suggestedPrompts.map(prompt => (
                  <button
                    key={prompt}
                    onClick={() => sendMessage(prompt)}
                    disabled={loading}
                    style={{
                      padding: '0.75rem 1rem',
                      backgroundColor: loading ? '#27323D' : '#151E27',
                      border: '1px solid #27323D',
                      borderRadius: '0.5rem',
                      color: loading ? '#8B98A5' : '#E8EDF2',
                      cursor: loading ? 'default' : 'pointer',
                      fontSize: '0.875rem',
                      textAlign: 'left',
                      transition: 'all 0.2s'
                    }}
                    onMouseEnter={(e) => {
                      if (!loading) {
                        e.currentTarget.style.backgroundColor = '#101720'
                        e.currentTarget.style.borderColor = '#6FA8DC'
                      }
                    }}
                    onMouseLeave={(e) => {
                      if (!loading) {
                        e.currentTarget.style.backgroundColor = '#151E27'
                        e.currentTarget.style.borderColor = '#27323D'
                      }
                    }}
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div style={{ flex: 1, overflowY: 'auto', marginBottom: '1.5rem', backgroundColor: '#101720', border: '1px solid #27323D', borderRadius: '0.5rem', padding: '1rem', display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '300px' }}>
            {messages.length === 0 ? (
              <div style={{ color: '#8B98A5', fontSize: '0.875rem' }}>Ask KALMAN about this device...</div>
            ) : (
              messages.map((msg, i) => (
                <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ fontSize: '0.75rem', color: '#8B98A5', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{msg.role === 'user' ? 'YOU' : 'KALMAN'}</div>
                  <div style={{ color: msg.role === 'user' ? '#E8EDF2' : '#6FA8DC', fontSize: '0.875rem', lineHeight: '1.8', backgroundColor: msg.role === 'user' ? 'transparent' : '#151E27', padding: msg.role === 'user' ? '0' : '1rem', borderRadius: msg.role === 'user' ? '0' : '0.375rem', whiteSpace: 'pre-wrap', wordWrap: 'break-word' }}>
                    {msg.role === 'assistant' ? (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                        {msg.content.split('\n').map((line, idx) => {
                          // Handle headers
                          if (line.startsWith('## ')) {
                            return <div key={idx} style={{ fontSize: '1rem', fontWeight: 'bold', color: '#6FA8DC', marginTop: '0.5rem' }}>{line.substring(3)}</div>
                          }
                          // Handle bold text
                          if (line.startsWith('- ')) {
                            const content = line.substring(2).replace(/\*\*(.*?)\*\*/g, '$1')
                            return <div key={idx} style={{ marginLeft: '1rem', display: 'flex', gap: '0.5rem' }}>
                              <span style={{ color: '#6FA8DC', fontWeight: 'bold' }}>•</span>
                              <span>{content}</span>
                            </div>
                          }
                          // Handle numbered lists
                          if (/^\d+\./.test(line)) {
                            const content = line.replace(/\*\*(.*?)\*\*/g, (match, p1) => p1)
                            return <div key={idx} style={{ marginLeft: '1rem', display: 'flex', gap: '0.5rem' }}>
                              <span style={{ color: '#6FA8DC', fontWeight: 'bold', minWidth: '1.5rem' }}>{line.match(/^\d+/)[0]}.</span>
                              <span>{content.replace(/^\d+\.\s*/, '')}</span>
                            </div>
                          }
                          // Handle regular text with bold
                          if (line.trim() && !line.startsWith('#')) {
                            return <div key={idx} style={{ color: '#E8EDF2' }}>
                              {line.split(/(\*\*.*?\*\*)/g).map((part, j) =>
                                part.startsWith('**')
                                  ? <span key={j} style={{ fontWeight: 'bold', color: '#6FA8DC' }}>{part.slice(2, -2)}</span>
                                  : <span key={j}>{part}</span>
                              )}
                            </div>
                          }
                          return null
                        })}
                      </div>
                    ) : (
                      msg.content
                    )}
                  </div>
                </div>
              ))
            )}
            {loading && <div style={{ color: '#8B98A5', fontSize: '0.875rem' }}>KALMAN is analyzing device {device.device_id}...</div>}
          </div>

          {error && <div style={{ color: '#D96565', fontSize: '0.875rem', marginBottom: '1rem', backgroundColor: '#151E27', padding: '0.75rem', borderRadius: '0.375rem' }}>Error: {error}</div>}

          <div style={{ display: 'flex', gap: '0.75rem' }}>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage(input)}
              placeholder="Ask a custom question..."
              disabled={loading}
              style={{
                flex: 1,
                padding: '0.75rem 1rem',
                backgroundColor: '#151E27',
                border: '1px solid #27323D',
                borderRadius: '0.5rem',
                color: '#E8EDF2',
                fontSize: '0.875rem'
              }}
            />
            <button
              onClick={() => sendMessage(input)}
              disabled={loading || !input.trim() || !device}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: loading || !input.trim() || !device ? '#27323D' : '#6FA8DC',
                border: 'none',
                borderRadius: '0.5rem',
                color: loading || !input.trim() || !device ? '#8B98A5' : '#0B1016',
                cursor: loading || !input.trim() || !device ? 'default' : 'pointer',
                fontWeight: 'bold',
                fontSize: '0.875rem',
                transition: 'all 0.2s'
              }}
            >
              SEND
            </button>
          </div>
        </>
      )}

      {deviceError && !device && !loading && <div style={{ color: '#D96565', marginTop: '1rem' }}>Error loading device: {deviceError}</div>}
    </div>
  )
}

function App() {
  const [currentPage, setCurrentPage] = useState<Page>('command')

  const renderPage = () => {
    switch (currentPage) {
      case 'command': return <CommandCenter />
      case 'devices': return <DeviceExplorer />
      case 'operations': return <Operations />
      case 'ai': return <AIAssistant />
      default: return <CommandCenter />
    }
  }

  const navItems = [
    { id: 'command', label: 'COMMAND CENTER' },
    { id: 'devices', label: 'DEVICE EXPLORER' },
    { id: 'operations', label: 'OPERATIONS' },
    { id: 'ai', label: 'KALMAN AI' }
  ]

  return (
    <div style={{
      width: '100%',
      height: '100vh',
      backgroundColor: '#0B1016',
      color: '#E8EDF2',
      display: 'flex',
      flexDirection: 'column',
      fontFamily: 'system-ui, -apple-system, sans-serif',
      overflow: 'hidden'
    }}>
      <div style={{
        backgroundColor: '#101720',
        borderBottom: '1px solid #27323D',
        padding: '1.5rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0
      }}>
        <div style={{ textAlign: 'center' }}>
          <h1 style={{ fontSize: '1.25rem', color: '#6FA8DC', margin: 0, fontWeight: 'bold', letterSpacing: '0.05em' }}>KALMAN</h1>
          <p style={{ fontSize: '0.75rem', color: '#8B98A5', margin: 0, marginTop: '0.25rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Medical Equipment Safety Intelligence</p>
        </div>
      </div>

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        <div style={{
          width: '220px',
          backgroundColor: '#101720',
          borderRight: '1px solid #27323D',
          padding: '1rem',
          display: 'flex',
          flexDirection: 'column',
          overflowY: 'auto',
          flexShrink: 0
        }}>
          <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
            {navItems.map(item => (
              <button
                key={item.id}
                onClick={() => setCurrentPage(item.id as Page)}
                style={{
                  width: '100%',
                  padding: '0.75rem 1rem',
                  backgroundColor: currentPage === item.id ? '#151E27' : 'transparent',
                  border: 'none',
                  borderLeft: currentPage === item.id ? '3px solid #6FA8DC' : '3px solid transparent',
                  color: currentPage === item.id ? '#E8EDF2' : '#8B98A5',
                  textAlign: 'left',
                  cursor: 'pointer',
                  fontSize: '0.75rem',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  transition: 'all 0.2s'
                }}
                onMouseEnter={(e) => {
                  if (currentPage !== item.id) {
                    e.currentTarget.style.backgroundColor = '#151E27'
                    e.currentTarget.style.color = '#E8EDF2'
                  }
                }}
                onMouseLeave={(e) => {
                  if (currentPage !== item.id) {
                    e.currentTarget.style.backgroundColor = 'transparent'
                    e.currentTarget.style.color = '#8B98A5'
                  }
                }}>
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          <main style={{ flex: 1, overflowY: 'auto', backgroundColor: '#0B1016' }}>
            {renderPage()}
          </main>
        </div>
      </div>
    </div>
  )
}

export default App
