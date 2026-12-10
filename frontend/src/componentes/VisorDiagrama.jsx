import { useMemo } from 'react'

/** RF-13: muestra el SVG como imagen, sin ejecutar su contenido. */
export default function VisorDiagrama({ tipo, version, children }) {
  const fuente = useMemo(() => `data:image/svg+xml;charset=utf-8,${encodeURIComponent(version.svg)}`, [version.svg])
  return (
    <div className="hoja flex flex-col gap-4 p-6">
      <div className="overflow-auto max-h-[70vh]">
        <img src={fuente} alt={`Diagrama de ${tipo}, versión ${version.numero}`} className="max-w-none mx-auto" />
      </div>
      {children}
    </div>
  )
}
