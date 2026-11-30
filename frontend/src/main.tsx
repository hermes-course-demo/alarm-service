import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import './styles.css'
import { Dashboard } from './pages/Dashboard'
import { DeviceDetail } from './pages/DeviceDetail'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <header className="topbar">
        <Link to="/" className="brand">
          Alarm Dashboard
        </Link>
      </header>
      <main className="page">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/devices/:deviceId" element={<DeviceDetail />} />
        </Routes>
      </main>
    </BrowserRouter>
  </StrictMode>,
)
