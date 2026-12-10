import { useState } from 'react'

const TIPOS = {
  sistema: 'Sistema en estudio',
  persona: 'Persona',
  externo: 'Sistema externo',
  contenedor: 'Contenedor',
}
const COLORES = {
  sistema: 'bg-marca',
  persona: 'bg-marca-oscura',
  externo: 'bg-[#5f6670]',
  contenedor: 'bg-[#438dd5]',
}
const FILTROS = [[null, 'Todos'], [1, 'Contexto'], [2, 'Contenedor']]

function etiqueta(e) {
  let texto = e.nombre
  if (e.tecnologia) texto += ` (${e.tecnologia})`
  if (e.variante) texto += `: ${e.variante}`
  return texto
}

/** RF-11: cada elemento con la regla que lo produjo y su evidencia, con el
 * formato de las tablas de resultados del Anexo C. */
export default function ListaElementos({ elementos }) {
  const [nivel, setNivel] = useState(null)
  const visibles = nivel ? elementos.filter((e) => e.nivel === nivel) : elementos
  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex flex-col gap-2 max-w-2xl">
          <h1 className="titulo">De dónde sale cada elemento</h1>
          <p className="text-base text-suave">
            Cada fila muestra la regla que identificó el elemento y el archivo que lo justifica.
          </p>
        </div>
        <div className="seg" role="tablist" aria-label="Filtrar por nivel">
          {FILTROS.map(([valor, texto]) => (
            <button key={texto} role="tab" aria-selected={nivel === valor} onClick={() => setNivel(valor)}>
              {texto}
            </button>
          ))}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="tabla min-w-[880px]">
          <thead>
            <tr>
              <th scope="col" className="w-[24%]">Elemento</th>
              <th scope="col" className="w-[20%]">Tipo</th>
              <th scope="col" className="w-[14%]">Regla</th>
              <th scope="col">Archivo que lo justifica</th>
            </tr>
          </thead>
          <tbody>
            {visibles.map((e, i) => (
              <tr key={i}>
                <th scope="row" className="font-semibold">
                  {etiqueta(e)}
                  {e.servicios.length > 1 && (
                    <div className="text-xs font-normal text-suave">{e.servicios.join(', ')}</div>
                  )}
                </th>
                <td>
                  <div className="flex items-center gap-2">
                    <span className={`flex-none w-3 h-3 rounded-sm ${e.opcional
                      ? 'border-2 border-dashed border-[#5f6670]' : COLORES[e.tipo]}`} />
                    {TIPOS[e.tipo]}{e.direccion === 'entrante' ? ' (entrante)' : ''}{e.opcional ? ', opcional' : ''}
                  </div>
                </td>
                <td><code className="font-mono text-[13px] text-marca-oscura">{e.regla}</code></td>
                <td className="font-mono text-[13px] break-all">
                  {e.evidencia.slice(0, 3).map((ev, j) => (
                    <div key={j}>
                      {ev.ruta}{ev.linea ? `:${ev.linea}` : ''}{' '}
                      <span className="font-sans text-suave">{ev.detalle}</span>
                    </div>
                  ))}
                  {e.evidencia.length > 3 && <div className="font-sans text-suave">y {e.evidencia.length - 3} más</div>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-[13px] text-suave">Las reglas y sus listas están en el archivo de configuración del sistema.
      </p>
    </>
  )
}
