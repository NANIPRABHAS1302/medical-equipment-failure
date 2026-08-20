import React from 'react'
import { BarChart3, Settings, Zap, AlertCircle, Ticket, LogSquare, Brain } from 'lucide-react'

interface SidebarProps {
  open: boolean
  onNavigate: (page: string) => void
}

const navItems = [
  { id: 'overview', label: 'OVERVIEW', icon: BarChart3 },
  { id: 'devices', label: 'DEVICES', icon: Settings },
  { id: 'risk', label: 'RISK ENGINE', icon: Zap },
  { id: 'alerts', label: 'ALERTS', icon: AlertCircle },
  { id: 'tickets', label: 'TICKETS', icon: Ticket },
  { id: 'audit', label: 'AUDIT', icon: LogSquare },
  { id: 'ai', label: 'KALMAN AI', icon: Brain }
]

export default function Sidebar({ open, onNavigate }: SidebarProps) {
  return (
    <>
      {open && (
        <aside style={{ width: '224px', borderRight: '1px solid #202A33', backgroundColor: '#0D1217', display: 'flex', flexDirection: 'column', padding: '1rem' }}>
          <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
            {navItems.map(item => (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                style={{ width: '100%', display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.5rem 1rem', borderRadius: '0.375rem', fontSize: '0.875rem', border: 'none', backgroundColor: 'transparent', color: '#7D8A94', cursor: 'pointer', transition: 'all 0.2s' }}
                onMouseEnter={(e) => { e.currentTarget.style.backgroundColor = '#111820'; e.currentTarget.style.color = '#E8EEF2' }}
                onMouseLeave={(e) => { e.currentTarget.style.backgroundColor = 'transparent'; e.currentTarget.style.color = '#7D8A94' }}
              >
                <item.icon size={18} />
                {item.label}
              </button>
            ))}
          </nav>

          <div style={{ borderTop: '1px solid #202A33', paddingTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.25rem', fontSize: '0.75rem' }}>
            <div style={{ color: '#7D8A94', textTransform: 'uppercase', padding: '1rem 1rem 0.5rem 1rem' }}>STATUS</div>
            <div style={{ padding: '0.25rem 1rem' }}>
              <span style={{ color: '#38D996' }}>●</span> ML READY
            </div>
            <div style={{ padding: '0.25rem 1rem' }}>
              <span style={{ color: '#38D996' }}>●</span> DATA READY
            </div>
            <div style={{ padding: '0.25rem 1rem' }}>
              <span style={{ color: '#38D996' }}>●</span> LLM READY
            </div>
          </div>
        </aside>
      )}
    </>
  )
}
