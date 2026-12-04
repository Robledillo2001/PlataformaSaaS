import './App.css'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Inicio from './pages/Inicio'
import Navbar from './components/Navbar'
import Fincas from './pages/Fincas'
import DetalleFinca from './pages/DetalleFinca';
import NuevaFinca from './pages/NuevaFinca';


function App() {

  return (
    <BrowserRouter>
        <Navbar/>
        <main>
          <Routes>
            <Route path="/" element={<Inicio />} />
            <Route path="/fincas" element={<Fincas />} />
            <Route path="/fincas/nueva" element={<NuevaFinca />} />
            <Route path="/fincas/:id" element={<DetalleFinca />} />
          </Routes>
        </main>
    </BrowserRouter>
  )
}

export default App
