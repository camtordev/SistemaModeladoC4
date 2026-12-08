import { useState } from 'react'
import Carga from './paginas/Carga.jsx'
import Historial from './paginas/Historial.jsx'
import Resultado from './paginas/Resultado.jsx'

/** Navegación entre las tres páginas de la interfaz (Tabla 29). */
export default function App() {
  const [pagina, setPagina] = useState('carga')
  const [analisisId, setAnalisisId] = useState(null)

  const abrir = (id) => {
    setAnalisisId(id)
    setPagina('resultado')
  }
  const enlace = (destino, texto) => (
    <button
      onClick={() => setPagina(destino)}
      className={`px-3 py-1 rounded ${
        pagina === destino ? 'bg-blue-700 text-white' : 'text-blue-700 hover:bg-blue-50'
      }`}
    >
      {texto}
    </button>
  )

  return (
    <div className="max-w-6xl mx-auto p-6 space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-slate-800">Modelador C4</h1>
        <nav className="flex gap-2">
          {enlace('carga', 'Nuevo análisis')}
          {enlace('historial', 'Historial')}
        </nav>
      </header>
      {pagina === 'carga' && <Carga onAnalizado={abrir} />}
      {pagina === 'historial' && <Historial onAbrir={abrir} />}
      {pagina === 'resultado' && analisisId && <Resultado id={analisisId} />}
    </div>
  )
}
