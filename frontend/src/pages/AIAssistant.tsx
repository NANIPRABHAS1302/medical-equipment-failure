import React, { useState } from 'react'
import { apiClient } from '../lib/api'

export default function AIAssistant() {
  const [deviceId, setDeviceId] = useState(13038)
  const [message, setMessage] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)

  const handleAsk = async () => {
    if (!message.trim()) return
    setLoading(true)
    setResponse('')
    try {
      const res = await apiClient.ai.chat(deviceId, message)
      setResponse(res.data.response)
    } catch (e) {
      setResponse(`Error: ${e.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-6 max-w-2xl">
      <h2 className="text-2xl font-bold mb-1">KALMAN AI</h2>
      <p className="text-[#7D8A94] mb-6">System Interpretation Engine</p>

      <div className="bg-[#0D1217] border border-[#202A33] rounded p-4 mb-6">
        <div className="text-sm mb-4">
          <div className="text-[#7D8A94] uppercase text-xs mb-2">Selected Device</div>
          <div className="font-mono text-2xl text-[#20D5E8]">Device {deviceId}</div>
        </div>
        <input
          type="number"
          value={deviceId}
          onChange={(e) => setDeviceId(parseInt(e.target.value))}
          className="w-full bg-[#111820] border border-[#202A33] rounded px-3 py-2 text-sm"
          placeholder="Device ID"
        />
      </div>

      <div className="space-y-3 mb-6">
        <div className="text-xs uppercase text-[#7D8A94] mb-2">Suggested Questions</div>
        {[
          'Why is this device high risk?',
          'What are the top risk drivers?',
          'Why was a ticket created?',
          'What should a human review?'
        ].map(q => (
          <button
            key={q}
            onClick={() => setMessage(q)}
            className="w-full text-left bg-[#0D1217] border border-[#202A33] rounded px-4 py-2 text-sm hover:border-[#20D5E8] transition"
          >
            {q}
          </button>
        ))}
      </div>

      <textarea
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Ask KALMAN AI..."
        className="w-full bg-[#0D1217] border border-[#202A33] rounded px-4 py-3 text-sm mb-4 h-24"
      />

      <button
        onClick={handleAsk}
        disabled={loading}
        className="w-full bg-[#20D5E8] text-[#080B0F] font-bold py-2 rounded hover:opacity-80 disabled:opacity-50"
      >
        {loading ? 'ANALYZING...' : 'ANALYZE'}
      </button>

      {response && (
        <div className="mt-6 bg-[#0D1217] border border-[#202A33] rounded p-4">
          <div className="text-xs uppercase text-[#7D8A94] mb-3">Analysis Result</div>
          <div className="text-sm leading-relaxed whitespace-pre-wrap">{response}</div>
        </div>
      )}
    </div>
  )
}
