import { useState } from 'react'
import { guardarVersion } from '../servicios/api.js'

const ALTO_LINEA = 22

/** RF-16 y RF-17: edición del código PlantUML. Si el código tiene errores,
 * se muestra el mensaje y la línea, y se conserva la versión anterior. */
export default function EditorPlantUML({ id, tipo, codigo, onGuardado, versiones, previa }) {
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
      setEstado({ guardando: false, error: `${error.message}${linea}`, linea: error.datos?.linea })
    }
  }

  const descartar = () => {
    setTexto(codigo)
    setEstado({ guardando: false, error: null })
  }

  const lineas = texto.split('\n').length

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="titulo">Editar código PlantUML</h1>
        <div className="flex flex-wrap gap-2">
          <button className="btn" onClick={descartar} disabled={estado.guardando || texto === codigo}>
            Descartar cambios
          </button>
          <button className="btn btn-p" onClick={generar} disabled={estado.guardando || texto === codigo}>
            {estado.guardando ? 'Generando…' : 'Guardar versión nueva'}
          </button>
        </div>
      </div>

      <div className="flex flex-wrap gap-6 items-start">
        <aside className="tarjeta flex-[1_1_200px] min-w-0 p-3">{versiones}</aside>

        <section className="flex-[999_1_380px] min-w-0 flex flex-col gap-2.5">
          <h2 className="text-[15px] font-semibold">Código</h2>
          {estado.error && (
            <p role="alert" className="px-3.5 py-3 text-sm rounded-md bg-[#fdecea] text-[#8a1c12]
              border border-[#f3b8b1]">El diagrama no se generó: {estado.error}</p>
          )}
          <div className="max-h-[70vh] overflow-y-auto rounded-lg bg-tinta text-[#e6ebf0] font-mono text-[13px]">
            <div className="relative flex py-4" style={{ lineHeight: `${ALTO_LINEA}px` }}>
              {estado.linea && (
                <div aria-hidden="true" className="absolute inset-x-0 pointer-events-none
                  bg-[#f05246]/20 shadow-[inset_3px_0_0_#f05246]"
                  style={{ top: 16 + (estado.linea - 1) * ALTO_LINEA, height: ALTO_LINEA }} />
              )}
              <div aria-hidden="true" className="flex-none w-12 pr-3 text-right text-[#8b97a5] select-none">
                {Array.from({ length: lineas }, (_, i) => <div key={i}>{i + 1}</div>)}
              </div>
              <textarea value={texto} onChange={(e) => setTexto(e.target.value)} spellCheck={false}
                aria-label="Código PlantUML" wrap="off" rows={lineas + 1}
                className="flex-1 min-w-0 pr-4 bg-transparent resize-none overflow-y-hidden" />
            </div>
          </div>
        </section>

        <section className="flex-[999_1_420px] min-w-0 flex flex-col gap-2.5">{previa}</section>
      </div>
    </>
  )
}
