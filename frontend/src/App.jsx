// Enrutado simple por estado de sesión/rol: login inicial y una vista por rol con el mismo layout
import { useAuth } from './context/AuthContext'
import LoginPage from './pages/LoginPage'
import ClientePage from './pages/ClientePage'
import EstilistaPage from './pages/EstilistaPage'
import AdminPage from './pages/AdminPage'

export default function App() {
  const { user, loading } = useAuth()

  if (loading) {
    return <div className="center-page"><p className="muted">Cargando...</p></div>
  }
  if (!user) return <LoginPage />

  if (user.rol === 'administrador') return <AdminPage />
  if (user.rol === 'estilista') return <EstilistaPage />
  return <ClientePage />
}
