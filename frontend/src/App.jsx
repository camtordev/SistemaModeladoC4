import { useState } from 'react'
import Carga from './paginas/Carga.jsx'
import Historial from './paginas/Historial.jsx'
import Resultado from './paginas/Resultado.jsx'

const ICONOS = {
  carga: <path d="M12 5v14M5 12h14" />,
  historial: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>,
}

/** Navegación entre las tres páginas de la interfaz (Tabla 29). */
export default function App() {
  const [pagina, setPagina] = useState('carga')
  const [analisisId, setAnalisisId] = useState(null)

  const abrir = (id) => {
    setAnalisisId(id)
    setPagina('resultado')
  }
  const enlace = (destino, texto) => (
    <button onClick={() => setPagina(destino)} aria-current={pagina === destino ? 'page' : undefined}>
      <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        strokeWidth="2" strokeLinecap="round">{ICONOS[destino]}</svg>
      {texto}
    </button>
  )

  return (
    <div className="flex flex-wrap min-h-screen">
      <aside className="flex-[1_1_220px] flex flex-col gap-8 px-4 py-6 bg-white border-r border-borde">
        <span className="px-3 font-bold text-base">Modelador C4</span>
        <nav className="nav flex flex-col gap-1" aria-label="Principal">
          {enlace('carga', 'Nuevo análisis')}
          {enlace('historial', 'Historial')}
        </nav>
        <p className="mt-auto px-3 text-[13px] text-suave">Funciona en este equipo, sin internet.</p>
      </aside>
      <main className="flex-[999_1_560px] min-w-0 flex flex-col gap-7 p-10">
        {pagina === 'carga' && <Carga onAnalizado={abrir} />}
        {pagina === 'historial' && <Historial onAbrir={abrir} />}
        {pagina === 'resultado' && analisisId && <Resultado id={analisisId} />}
      </main>
    </div>
  )
}
