// Panel cliente: reservar turno, ver/cancelar mis turnos y ver puntos/canjear premios
import { useEffect, useState } from 'react'
import { api } from '../api/client'
import Layout from '../components/Layout'

export default function ClientePage() {
  const [servicios, setServicios] = useState([])
  const [estilistas, setEstilistas] = useState([])
  const [premios, setPremios] = useState([])
  const [turnos, setTurnos] = useState([])
  const [puntos, setPuntos] = useState({ saldo: 0, movimientos: [] })
  const [form, setForm] = useState({ estilista_id: '', fecha_hora: '', servicio_ids: [] })
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  async function cargar() {
    const [s, e, p, t, pts] = await Promise.all([
      api('/servicios'), api('/estilistas'), api('/premios'), api('/turnos'), api('/puntos')
    ])
    setServicios(s); setEstilistas(e); setPremios(p); setTurnos(t); setPuntos(pts)
  }

  useEffect(() => { cargar().catch((e) => setErr(e.message)) }, [])

  function toggleServicio(id) {
    setForm((f) => {
      const has = f.servicio_ids.includes(id)
      return { ...f, servicio_ids: has ? f.servicio_ids.filter((x) => x !== id) : [...f.servicio_ids, id] }
    })
  }

  async function reservar(e) {
    e.preventDefault(); setErr(''); setMsg('')
    try {
      // fecha_hora se envía en ISO con timezone (el input datetime-local es local)
      const iso = new Date(form.fecha_hora).toISOString()
      await api('/turnos', { method: 'POST', body: { estilista_id: Number(form.estilista_id), fecha_hora: iso, servicio_ids: form.servicio_ids } })
      setMsg('Turno reservado con éxito.')
      setForm({ estilista_id: '', fecha_hora: '', servicio_ids: [] })
      await cargar()
    } catch (e2) { setErr(e2.message) }
  }

  async function cancelar(id) {
    setErr(''); setMsg('')
    try { await api(`/turnos/${id}/cancelar`, { method: 'POST' }); setMsg('Turno cancelado.'); await cargar() }
    catch (e2) { setErr(e2.message) }
  }

  async function canjear(premio_id) {
    setErr(''); setMsg('')
    try { await api('/canjes', { method: 'POST', body: { premio_id } }); setMsg('Canje realizado.'); await cargar() }
    catch (e2) { setErr(e2.message) }
  }

  const nombreServicio = (id) => servicios.find((s) => s.id === id)?.nombre || `Servicio #${id}`
  const nombreEstilista = (id) => estilistas.find((e) => e.id === id)?.nombre || `Estilista #${id}`

  return (
    <Layout title="Panel de cliente" subtitle="Reservá turnos, consultá tu agenda y canjeá tus puntos.">
      {err && <div className="error">{err}</div>}
      {msg && <div className="success">{msg}</div>}
      <div className="grid grid-2" style={{ marginTop: 16 }}>
        <div className="panel">
          <h3>Reservar turno</h3>
          <form onSubmit={reservar}>
            <label>Estilista</label>
            <select value={form.estilista_id} onChange={(e) => setForm({ ...form, estilista_id: e.target.value })} required>
              <option value="">Seleccionar...</option>
              {estilistas.map((es) => <option key={es.id} value={es.id}>{es.nombre}</option>)}
            </select>
            <label>Fecha y hora</label>
            <input type="datetime-local" value={form.fecha_hora} onChange={(e) => setForm({ ...form, fecha_hora: e.target.value })} required />
            <label>Servicios</label>
            <div>
              {servicios.map((s) => (
                <label key={s.id} style={{ display: 'flex', gap: 8, alignItems: 'center', margin: '6px 0', color: 'var(--text)' }}>
                  <input type="checkbox" style={{ width: 'auto' }} checked={form.servicio_ids.includes(s.id)} onChange={() => toggleServicio(s.id)} />
                  <span>{s.nombre} <span className="muted">(${s.precio} · {s.duracion_min} min)</span></span>
                </label>
              ))}
              {servicios.length === 0 && <p className="muted">No hay servicios disponibles.</p>}
            </div>
            <button className="btn" type="submit" disabled={!form.estilista_id || !form.fecha_hora || form.servicio_ids.length === 0}>Reservar</button>
          </form>
        </div>

        <div className="panel">
          <h3>Mis puntos</h3>
          <p style={{ fontSize: 28, margin: '4px 0', color: 'var(--primary)' }}><strong>{puntos.saldo}</strong> <span className="muted" style={{ fontSize: 14 }}>puntos</span></p>
          <h4 style={{ margin: '14px 0 8px' }}>Premios disponibles</h4>
          <ul className="list">
            {premios.map((p) => (
              <li key={p.id}>
                <div>
                  <div>{p.nombre}</div>
                  <div className="meta">{p.puntos_requeridos} pts · {p.tipo === 'descuento' ? `Descuento ${p.descuento_porcentaje}%` : 'Servicio gratis'}</div>
                </div>
                <button className="btn small" onClick={() => canjear(p.id)} disabled={puntos.saldo < p.puntos_requeridos}>Canjear</button>
              </li>
            ))}
            {premios.length === 0 && <li className="muted">No hay premios disponibles.</li>}
          </ul>
        </div>
      </div>

      <div className="panel" style={{ marginTop: 16 }}>
        <h3>Mis turnos</h3>
        <ul className="list">
          {turnos.map((t) => (
            <li key={t.id}>
              <div>
                <div><strong>{new Date(t.fecha_hora).toLocaleString()}</strong> · {nombreEstilista(t.estilista_id)}</div>
                <div className="meta">{t.servicios.map((ts) => nombreServicio(ts.servicio_id)).join(', ')}</div>
              </div>
              <div className="row">
                <span className={`status ${t.estado}`}>{t.estado}</span>
                {t.estado === 'reservado' && <button className="btn small danger" onClick={() => cancelar(t.id)}>Cancelar</button>}
              </div>
            </li>
          ))}
          {turnos.length === 0 && <li className="muted">No tenés turnos todavía.</li>}
        </ul>
      </div>
    </Layout>
  )
}
