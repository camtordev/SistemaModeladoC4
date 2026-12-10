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
  return (
    <>
      <div className="flex flex-col gap-2 max-w-2xl">
        <h1 className="titulo">Historial de análisis</h1>
        <p className="text-base text-suave">Los análisis guardados en este equipo, con sus diagramas y versiones.</p>
      </div>
      {!lista.length ? <p className="text-suave">Todavía no hay análisis.</p> : (
        <div className="overflow-x-auto">
          <table className="tabla min-w-[640px]">
            <thead>
              <tr>
                <th scope="col">Proyecto</th>
                <th scope="col">Analizado</th>
                <th scope="col">Laravel</th>
                <th scope="col">Elementos</th>
                <th scope="col"><span className="sr-only">Acción</span></th>
              </tr>
            </thead>
            <tbody>
              {lista.map((a) => (
                <tr key={a.id} onClick={() => onAbrir(a.id)} className="cursor-pointer hover:bg-[#eef2f6]">
                  <th scope="row" className="font-mono text-[13px] font-medium align-middle!">{a.nombre_proyecto}</th>
                  <td className="align-middle!">{new Date(a.fecha).toLocaleString()}</td>
                  <td className="align-middle!">{a.version_laravel || '—'}</td>
                  <td className="align-middle!">{a.elementos}</td>
                  {/* El clic del botón llega a la fila, que abre el análisis. */}
                  <td className="py-1.5!"><button className="min-h-11 font-semibold text-[#0d569c]">Abrir</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}
