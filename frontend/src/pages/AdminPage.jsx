// Panel administrador: gestión de estilistas, servicios y premios (más opciones que otros roles)
import { useEffect, useState } from 'react'
import { api } from '../api/client'
import Layout from '../components/Layout'

export default function AdminPage() {
  const [estilistas, setEstilistas] = useState([])
  const [servicios, setServicios] = useState([])
  const [premios, setPremios] = useState([])
  const [err, setErr] = useState('')
  const [msg, setMsg] = useState('')

  const [nuevoEst, setNuevoEst] = useState({ nombre: '', email: '', password: '' })
  const [nuevoServ, setNuevoServ] = useState({ nombre: '', precio: '', duracion_min: '', puntos_otorgados: '' })
  const [nuevoPremio, setNuevoPremio] = useState({ nombre: '', puntos_requeridos: '', tipo: 'descuento', descuento_porcentaje: '', servicio_id: '' })

  async function cargar() {
    const [e, s, p] = await Promise.all([
      api('/admin/estilistas'), api('/admin/servicios'), api('/admin/premios')
    ])
    setEstilistas(e); setServicios(s); setPremios(p)
  }
  useEffect(() => { cargar().catch((e) => setErr(e.message)) }, [])

  function ok(m) { setMsg(m); setErr('') }
  function fail(e) { setErr(e.message); setMsg('') }

  async function crearEstilista(ev) {
    ev.preventDefault()
    try {
      await api('/admin/estilistas', { method: 'POST', body: nuevoEst })
      setNuevoEst({ nombre: '', email: '', password: '' }); ok('Estilista creado.'); await cargar()
    } catch (e) { fail(e) }
  }

  async function toggleEstilista(est) {
    try { await api(`/admin/estilistas/${est.id}`, { method: 'PATCH', body: { activo: !est.activo } }); ok('Estilista actualizado.'); await cargar() }
    catch (e) { fail(e) }
  }

  async function crearServicio(ev) {
    ev.preventDefault()
    try {
      await api('/admin/servicios', { method: 'POST', body: {
        nombre: nuevoServ.nombre,
        precio: Number(nuevoServ.precio),
        duracion_min: Number(nuevoServ.duracion_min),
        puntos_otorgados: Number(nuevoServ.puntos_otorgados || 0),
      } })
      setNuevoServ({ nombre: '', precio: '', duracion_min: '', puntos_otorgados: '' }); ok('Servicio creado.'); await cargar()
    } catch (e) { fail(e) }
  }

  async function toggleServicio(s) {
    try { await api(`/admin/servicios/${s.id}`, { method: 'PATCH', body: { activo: !s.activo } }); ok('Servicio actualizado.'); await cargar() }
    catch (e) { fail(e) }
  }

  async function crearPremio(ev) {
    ev.preventDefault()
    try {
      const body = {
        nombre: nuevoPremio.nombre,
        puntos_requeridos: Number(nuevoPremio.puntos_requeridos),
        tipo: nuevoPremio.tipo,
        descuento_porcentaje: nuevoPremio.tipo === 'descuento' ? Number(nuevoPremio.descuento_porcentaje) : null,
        servicio_id: nuevoPremio.tipo === 'servicio_gratis' ? Number(nuevoPremio.servicio_id) : null,
      }
      await api('/admin/premios', { method: 'POST', body })
      setNuevoPremio({ nombre: '', puntos_requeridos: '', tipo: 'descuento', descuento_porcentaje: '', servicio_id: '' })
      ok('Premio creado.'); await cargar()
    } catch (e) { fail(e) }
  }

  async function togglePremio(p) {
    try { await api(`/admin/premios/${p.id}`, { method: 'PATCH', body: { activo: !p.activo } }); ok('Premio actualizado.'); await cargar() }
    catch (e) { fail(e) }
  }

  return (
    <Layout title="Panel de administrador" subtitle="Gestioná estilistas, servicios y premios del sistema.">
      {err && <div className="error">{err}</div>}
      {msg && <div className="success">{msg}</div>}

      <div className="panel" style={{ marginTop: 16 }}>
        <h3>Estilistas</h3>
        <form className="inline-form" onSubmit={crearEstilista}>
          <div><label>Nombre</label><input value={nuevoEst.nombre} onChange={(e) => setNuevoEst({ ...nuevoEst, nombre: e.target.value })} required /></div>
          <div><label>Email</label><input type="email" value={nuevoEst.email} onChange={(e) => setNuevoEst({ ...nuevoEst, email: e.target.value })} required /></div>
          <div><label>Contraseña</label><input type="password" value={nuevoEst.password} onChange={(e) => setNuevoEst({ ...nuevoEst, password: e.target.value })} required minLength={8} /></div>
          <button className="btn" type="submit">Crear</button>
        </form>
        <table className="table">
          <thead><tr><th>Nombre</th><th>Email</th><th>Estado</th><th></th></tr></thead>
          <tbody>
            {estilistas.map((e) => (
              <tr key={e.id}>
                <td>{e.nombre}</td><td>{e.email}</td><td>{e.activo ? 'Activo' : 'Inactivo'}</td>
                <td><button className="btn small secondary" onClick={() => toggleEstilista(e)}>{e.activo ? 'Desactivar' : 'Activar'}</button></td>
              </tr>
            ))}
            {estilistas.length === 0 && <tr><td colSpan="4" className="muted">Sin estilistas.</td></tr>}
          </tbody>
        </table>
      </div>

      <div className="panel" style={{ marginTop: 16 }}>
        <h3>Servicios</h3>
        <form className="inline-form" onSubmit={crearServicio}>
          <div><label>Nombre</label><input value={nuevoServ.nombre} onChange={(e) => setNuevoServ({ ...nuevoServ, nombre: e.target.value })} required /></div>
          <div><label>Precio</label><input type="number" step="0.01" min="0" value={nuevoServ.precio} onChange={(e) => setNuevoServ({ ...nuevoServ, precio: e.target.value })} required /></div>
          <div><label>Duración (min)</label><input type="number" min="1" value={nuevoServ.duracion_min} onChange={(e) => setNuevoServ({ ...nuevoServ, duracion_min: e.target.value })} required /></div>
          <div><label>Puntos</label><input type="number" min="0" value={nuevoServ.puntos_otorgados} onChange={(e) => setNuevoServ({ ...nuevoServ, puntos_otorgados: e.target.value })} /></div>
          <button className="btn" type="submit">Crear</button>
        </form>
        <table className="table">
          <thead><tr><th>Nombre</th><th>Precio</th><th>Duración</th><th>Puntos</th><th>Estado</th><th></th></tr></thead>
          <tbody>
            {servicios.map((s) => (
              <tr key={s.id}>
                <td>{s.nombre}</td><td>${s.precio}</td><td>{s.duracion_min} min</td><td>{s.puntos_otorgados}</td><td>{s.activo ? 'Activo' : 'Inactivo'}</td>
                <td><button className="btn small secondary" onClick={() => toggleServicio(s)}>{s.activo ? 'Desactivar' : 'Activar'}</button></td>
              </tr>
            ))}
            {servicios.length === 0 && <tr><td colSpan="6" className="muted">Sin servicios.</td></tr>}
          </tbody>
        </table>
      </div>

      <div className="panel" style={{ marginTop: 16 }}>
        <h3>Premios</h3>
        <form className="inline-form" onSubmit={crearPremio}>
          <div><label>Nombre</label><input value={nuevoPremio.nombre} onChange={(e) => setNuevoPremio({ ...nuevoPremio, nombre: e.target.value })} required /></div>
          <div><label>Puntos req.</label><input type="number" min="1" value={nuevoPremio.puntos_requeridos} onChange={(e) => setNuevoPremio({ ...nuevoPremio, puntos_requeridos: e.target.value })} required /></div>
          <div><label>Tipo</label>
            <select value={nuevoPremio.tipo} onChange={(e) => setNuevoPremio({ ...nuevoPremio, tipo: e.target.value })}>
              <option value="descuento">Descuento</option>
              <option value="servicio_gratis">Servicio gratis</option>
            </select>
          </div>
          {nuevoPremio.tipo === 'descuento' ? (
            <div><label>% descuento</label><input type="number" min="1" max="100" value={nuevoPremio.descuento_porcentaje} onChange={(e) => setNuevoPremio({ ...nuevoPremio, descuento_porcentaje: e.target.value })} required /></div>
          ) : (
            <div><label>Servicio</label>
              <select value={nuevoPremio.servicio_id} onChange={(e) => setNuevoPremio({ ...nuevoPremio, servicio_id: e.target.value })} required>
                <option value="">Seleccionar...</option>
                {servicios.map((s) => <option key={s.id} value={s.id}>{s.nombre}</option>)}
              </select>
            </div>
          )}
          <button className="btn" type="submit">Crear</button>
        </form>
        <table className="table">
          <thead><tr><th>Nombre</th><th>Puntos</th><th>Tipo</th><th>Estado</th><th></th></tr></thead>
          <tbody>
            {premios.map((p) => (
              <tr key={p.id}>
                <td>{p.nombre}</td><td>{p.puntos_requeridos}</td>
                <td>{p.tipo === 'descuento' ? `Descuento ${p.descuento_porcentaje}%` : `Servicio gratis (#${p.servicio_id})`}</td>
                <td>{p.activo ? 'Activo' : 'Inactivo'}</td>
                <td><button className="btn small secondary" onClick={() => togglePremio(p)}>{p.activo ? 'Desactivar' : 'Activar'}</button></td>
              </tr>
            ))}
            {premios.length === 0 && <tr><td colSpan="5" className="muted">Sin premios.</td></tr>}
          </tbody>
        </table>
      </div>
    </Layout>
  )
}
