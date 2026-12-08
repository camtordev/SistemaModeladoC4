import { useEffect, useState } from 'react'
import { listarAnalisis } from '../servicios/api.js'

/** RF-19: análisis anteriores, del más reciente al más antiguo. */
export default function Historial({ onAbrir }) {
  const [lista, setLista] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    listarAnalisis().then(setLista).catch((e) => setError(e.message))
  }, [])

  if (error) return <p className="text-red-700">{error}</p>
  if (!lista) return <p>Cargando…</p>
  if (!lista.length) return <p className="text-slate-600">Todavía no hay análisis.</p>
  return (
    <table className="w-full bg-white rounded-lg shadow text-sm">
      <thead className="text-left bg-slate-100">
        <tr>
          <th className="p-2">Proyecto</th>
          <th className="p-2">Fecha</th>
          <th className="p-2">Laravel</th>
          <th className="p-2">Elementos</th>
        </tr>
      </thead>
      <tbody>
        {lista.map((a) => (
          <tr key={a.id} onClick={() => onAbrir(a.id)} className="border-t cursor-pointer hover:bg-blue-50">
            <td className="p-2">{a.nombre_proyecto}</td>
            <td className="p-2">{new Date(a.fecha).toLocaleString()}</td>
            <td className="p-2">{a.version_laravel || '—'}</td>
            <td className="p-2">{a.elementos}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
