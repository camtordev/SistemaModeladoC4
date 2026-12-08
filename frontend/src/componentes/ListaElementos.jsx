const TIPOS = {
  sistema: 'Sistema en estudio',
  persona: 'Persona',
  externo: 'Sistema externo',
  contenedor: 'Contenedor',
}

function etiqueta(e) {
  let texto = e.nombre
  if (e.tecnologia) texto += ` (${e.tecnologia})`
  if (e.variante) texto += `: ${e.variante}`
  if (e.opcional) texto += ' (opcional)'
  return texto
}

/** RF-11: cada elemento con la regla que lo produjo y su evidencia, con el
 * formato de las tablas de resultados del Anexo C. */
export default function ListaElementos({ elementos }) {
  return (
    <section className="bg-white rounded-lg shadow p-4">
      <h2 className="text-lg font-medium mb-3">Elementos identificados</h2>
      <table className="w-full text-sm">
        <thead className="text-left bg-slate-100">
          <tr><th className="p-2">Nivel</th><th className="p-2">Elemento</th><th className="p-2">Tipo</th>
            <th className="p-2">Regla</th><th className="p-2">Evidencia</th></tr>
        </thead>
        <tbody>
          {elementos.map((e, i) => (
            <tr key={i} className="border-t align-top">
              <td className="p-2">{e.nivel}</td>
              <td className="p-2">{etiqueta(e)}{e.servicios.length > 1 && (
                <div className="text-xs text-slate-500">{e.servicios.join(', ')}</div>)}</td>
              <td className="p-2">{TIPOS[e.tipo]}{e.direccion === 'entrante' ? ' (entrante)' : ''}</td>
              <td className="p-2 whitespace-nowrap">{e.regla}</td>
              <td className="p-2 text-xs">
                {e.evidencia.slice(0, 3).map((ev, j) => (
                  <div key={j}>{ev.ruta}{ev.linea ? `:${ev.linea}` : ''} {ev.detalle}</div>
                ))}
                {e.evidencia.length > 3 && <div className="text-slate-500">y {e.evidencia.length - 3} más</div>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
