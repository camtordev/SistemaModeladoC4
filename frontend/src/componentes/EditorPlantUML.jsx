import { useState } from 'react'
import { guardarVersion } from '../servicios/api.js'

/** RF-16 y RF-17: edición del código PlantUML. Si el código tiene errores,
 * se muestra el mensaje y la línea, y se conserva la versión anterior. */
export default function EditorPlantUML({ id, tipo, codigo, onGuardado }) {
  const [texto, setTexto] = useState(codigo)
  const [estado, setEstado] = useState({ guardando: false, error: null })

  const generar = async () => {
    setEstado({ guardando: true, error: null })
    try {
      await guardarVersion(id, tipo, texto)
      setEstado({ guardando: false, error: null })
      await onGuardado()
    } catch (error) {
      const linea = error.datos?.linea ? ` (línea ${error.datos.linea})` : ''
      setEstado({ guardando: false, error: `${error.message}${linea}` })
    }
  }

  return (
    <details className="space-y-2">
      <summary className="cursor-pointer text-sm text-slate-600">Editar el código PlantUML</summary>
      <textarea value={texto} onChange={(e) => setTexto(e.target.value)} spellCheck={false}
        className="w-full h-72 font-mono text-xs border rounded p-2" />
      {estado.error && <p className="text-sm text-red-700">El diagrama no se generó: {estado.error}</p>}
      <button onClick={generar} disabled={estado.guardando || texto === codigo}
        className="px-4 py-2 rounded bg-blue-700 text-white disabled:opacity-50">
        {estado.guardando ? 'Generando…' : 'Generar nueva versión'}
      </button>
    </details>
  )
}
