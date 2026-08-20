import React, { useState, useEffect } from 'react'
import { apiClient } from '../lib/api'

export default function Devices() {
  const [devices, setDevices] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiClient.devices.list()
      .then(res => setDevices(res.data.devices))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">DEVICE EXPLORER</h2>
      {loading ? <div>Loading...</div> : (
        <div className="bg-[#0D1217] border border-[#202A33] rounded overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[#202A33]">
                <th className="px-4 py-3 text-left text-[#7D8A94]">DEVICE ID</th>
                <th className="px-4 py-3 text-left text-[#7D8A94]">TYPE</th>
                <th className="px-4 py-3 text-left text-[#7D8A94]">MANUFACTURER</th>
                <th className="px-4 py-3 text-left text-[#7D8A94]">RISK</th>
                <th className="px-4 py-3 text-left text-[#7D8A94]">PRIORITY</th>
              </tr>
            </thead>
            <tbody>
              {devices.map(d => (
                <tr key={d.device_id} className="border-b border-[#202A33]">
                  <td className="px-4 py-3 font-mono">{d.device_id}</td>
                  <td className="px-4 py-3">{d.device_type.substring(0, 40)}</td>
                  <td className="px-4 py-3">{d.manufacturer}</td>
                  <td className="px-4 py-3">{(d.risk_score * 100).toFixed(0)}%</td>
                  <td className="px-4 py-3">{d.priority}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
