import { useMemo } from 'react'
import { urlDescarga } from '../servicios/api.js'

/** RF-13 y RF-15: muestra el SVG como imagen, sin ejecutar su contenido, y
 * ofrece las descargas en SVG y PlantUML. */
export default function VisorDiagrama({ id, tipo, version }) {
  const fuente = useMemo(() => `data:image/svg+xml;charset=utf-8,${encodeURIComponent(version.svg)}`, [version.svg])
  return (
    <div className="space-y-2">
      <div className="overflow-auto border rounded bg-white max-h-[70vh]">
        <img src={fuente} alt={`Diagrama de ${tipo}, versión ${version.numero}`} className="max-w-none" />
      </div>
      <div className="flex gap-3 text-sm">
        <a className="text-blue-700 underline" href={urlDescarga(id, tipo, version.numero, 'svg')}>Descargar SVG</a>
        <a className="text-blue-700 underline" href={urlDescarga(id, tipo, version.numero, 'puml')}>
          Descargar PlantUML
        </a>
      </div>
    </div>
  )
}
