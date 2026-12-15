// Panel estilista: muestra su agenda de turnos y permite marcarlos como realizados
import { useEffect, useState } from 'react'
import { api } from '../api/client'
import Layout from '../components/Layout'

export default function EstilistaPage() {
  const [turnos, setTurnos] = useState([])
  const [servicios, setServicios] = useState([])
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  async function cargar() {
    const [t, s] = await Promise.all([api('/turnos'), api('/servicios')])
    setTurnos(t)
    setServicios(s)
  }

  useEffect(() => { cargar().catch((e) => setErr(e.message)) }, [])

  async function realizar(id) {
    setErr(''); setMsg('')
    try {
      await api(`/turnos/${id}/realizar`, { method: 'POST' })
      setMsg('Turno marcado como realizado.')
      await cargar()
    } catch (e2) { setErr(e2.message) }
  }

  const nombreServicio = (id) => servicios.find((s) => s.id === id)?.nombre || `Servicio #${id}`

  return (
    <Layout title="Panel de estilista" subtitle="Revisá tu agenda y marcá los turnos realizados.">
      {err && <div className="error">{err}</div>}
      {msg && <div className="success">{msg}</div>}
      <div className="panel" style={{ marginTop: 16 }}>
        <h3>Mi agenda</h3>
        <ul className="list">
          {turnos.map((t) => (
            <li key={t.id}>
              <div>
                <div><strong>{new Date(t.fecha_hora).toLocaleString()}</strong></div>
                <div className="meta">Cliente #{t.cliente_id} · {t.servicios.map((ts) => nombreServicio(ts.servicio_id)).join(', ')}</div>
              </div>
              <div className="row">
                <span className={`status ${t.estado}`}>{t.estado}</span>
                {t.estado === 'reservado' && (
                  <button className="btn small" onClick={() => realizar(t.id)}>Marcar realizado</button>
                )}
              </div>
            </li>
          ))}
          {turnos.length === 0 && <li className="muted">No tenés turnos asignados.</li>}
        </ul>
      </div>
    </Layout>
  )
}
