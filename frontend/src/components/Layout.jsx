// Layout compartido: mismo header/colores para todos los roles, muestra usuario y logout
import { useAuth } from '../context/AuthContext'

export default function Layout({ title, subtitle, children }) {
  const { user, logout } = useAuth()
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">Turno Fácil</div>
        <div className="topbar-right">
          <span>{user?.nombre}</span>
          <span className="badge">{user?.rol}</span>
          <button className="btn small secondary" onClick={logout}>Salir</button>
        </div>
      </header>
      <main className="content">
        <h2 className="page-title">{title}</h2>
        {subtitle && <p className="page-sub">{subtitle}</p>}
        {children}
      </main>
    </div>
  )
}
