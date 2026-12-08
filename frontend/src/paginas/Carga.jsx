import { useState } from 'react'
import { enviarProyecto } from '../servicios/api.js'
import { esComprimido, filtrarArchivos } from '../servicios/seleccion.js'

/** RF-01: selección de la carpeta del proyecto y envío al backend. */
export default function Carga({ onAnalizado }) {
  const [archivos, setArchivos] = useState([])
  const [estado, setEstado] = useState({ cargando: false, error: null })

  const seleccionar = (evento) => {
    const todos = Array.from(evento.target.files)
    if (todos.some(esComprimido)) {
      setEstado({ cargando: false, error: 'Seleccione la carpeta del proyecto sin comprimir.' })
      setArchivos([])
      return
    }
    setEstado({ cargando: false, error: null })
    setArchivos(filtrarArchivos(todos))
  }

  const analizar = async () => {
    setEstado({ cargando: true, error: null })
    try {
      const { id } = await enviarProyecto(archivos)
      onAnalizado(id)
    } catch (error) {
      setEstado({ cargando: false, error: error.message })
    }
  }

  return (
    <section className="bg-white rounded-lg shadow p-6 space-y-4">
      <h2 className="text-lg font-medium">Cargar un proyecto Laravel</h2>
      <input type="file" webkitdirectory="" multiple onChange={seleccionar} className="block" />
      {archivos.length > 0 && (
        <p className="text-sm text-slate-600">{archivos.length} archivos analizables seleccionados.</p>
      )}
      {estado.error && <p className="text-sm text-red-700">{estado.error}</p>}
      <button
        onClick={analizar}
        disabled={!archivos.length || estado.cargando}
        className="px-4 py-2 rounded bg-blue-700 text-white disabled:opacity-50"
      >
        {estado.cargando ? 'Analizando…' : 'Analizar'}
      </button>
    </section>
  )
}
