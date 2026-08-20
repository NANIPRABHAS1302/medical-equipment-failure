import React from 'react'
import { Menu } from 'lucide-react'

interface TopBarProps {
  onMenuClick: () => void
}

export default function TopBar({ onMenuClick }: TopBarProps) {
  return (
    <div style={{ borderBottom: '1px solid #202A33', backgroundColor: '#0D1217', padding: '1rem 1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: '80px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <button onClick={onMenuClick} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#E8EEF2' }}>
          <Menu size={24} />
        </button>
        <div>
          <h1 style={{ fontSize: '1.5rem', fontWeight: 'bold', letterSpacing: '0.1em', color: '#20D5E8', margin: 0 }}>KALMAN</h1>
          <p style={{ fontSize: '0.75rem', color: '#7D8A94', textTransform: 'uppercase', letterSpacing: '0.05em', margin: 0 }}>MEDICAL EQUIPMENT SAFETY INTELLIGENCE</p>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', fontSize: '0.75rem' }}>
        <div style={{ textAlign: 'right' }}>
          <div style={{ color: '#38D996' }}>ONLINE</div>
          <div style={{ color: '#7D8A94' }}>ML ENGINE READY</div>
        </div>
      </div>
    </div>
  )
}
