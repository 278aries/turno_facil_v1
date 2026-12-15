// Pantalla de Login (pantalla inicial): autentica contra /login y delega al contexto
import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { api } from '../api/client'

export default function LoginPage() {
  const { login } = useAuth()
  // modo "login" o "registro" para alternar entre ingresar y registrarse como cliente
  const [modo, setModo] = useState('login')
  const [nombre, setNombre] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function onSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      if (modo === 'registro') {
        // registra cliente en /registro y luego inicia sesión automáticamente
        await api('/registro', {
          method: 'POST',
          auth: false,
          body: { nombre: nombre.trim(), email: email.trim(), password },
        })
      }
      await login(email.trim(), password)
    } catch (err) {
      setError(err.message || (modo === 'registro' ? 'No se pudo registrar' : 'No se pudo iniciar sesión'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="center-page">
      <div className="card login-card">
        <h1 className="brand">Turno Fácil</h1>
        <p className="subtitle">
          {modo === 'login' ? 'Ingresá para gestionar tus turnos' : 'Creá tu cuenta de cliente'}
        </p>
        <form onSubmit={onSubmit}>
          {modo === 'registro' && (
            <>
              <label>Nombre</label>
              <input value={nombre} onChange={(e) => setNombre(e.target.value)} required placeholder="Tu nombre" />
            </>
          )}
          <label>Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required placeholder="tu@email.com" />
          <label>Contraseña</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} placeholder="Mínimo 8 caracteres" />
          {error && <div className="error">{error}</div>}
          <button className="btn" type="submit" disabled={loading} style={{ width: '100%' }}>
            {loading ? 'Procesando...' : (modo === 'login' ? 'Ingresar' : 'Registrarme')}
          </button>
        </form>
        <button
          type="button"
          className="link-btn"
          onClick={() => { setModo(modo === 'login' ? 'registro' : 'login'); setError('') }}
        >
          {modo === 'login' ? '¿No tenés cuenta? Registrate como cliente' : '¿Ya tenés cuenta? Ingresá'}
        </button>
        <p className="muted" style={{ marginTop: 16 }}>
          Acceso para clientes, estilistas y administradores.
        </p>
      </div>
    </div>
  )
}
