/** RF-14: versiones declaradas, archivos y advertencias. */
export default function Resumen({ analisis }) {
  const dato = (titulo, valor) => (
    <><dt className="text-suave">{titulo}</dt><dd className="font-semibold">{valor ?? '—'}</dd></>
  )
  const { advertencias, no_analizables: noAnalizables } = analisis
  return (
    <aside className="tarjeta flex-[1_1_280px] min-w-0 divide-y divide-linea">
      <section className="flex flex-col gap-3 p-5">
        <h2 className="text-base font-semibold">Resumen</h2>
        <dl className="grid grid-cols-2 gap-x-3 gap-y-2.5 text-sm">
          {dato('Laravel', analisis.version_laravel)}
          {dato('PHP', analisis.version_php)}
          {dato('Archivos analizados', analisis.archivos_analizados)}
          {dato('No analizables', noAnalizables.length)}
          {dato('Advertencias', advertencias.length)}
          {dato('Versión de las reglas', analisis.version_reglas)}
        </dl>
      </section>
      {advertencias.length > 0 && (
        <section className="flex flex-col gap-2.5 p-5">
          <h2 className="text-base font-semibold">Advertencias</h2>
          {advertencias.map((a) => <p key={a} className="text-sm text-[#7a4f00]">{a}</p>)}
        </section>
      )}
      {noAnalizables.length > 0 && (
        <section className="flex flex-col gap-2.5 p-5">
          <h2 className="text-base font-semibold">Archivos que no se pudieron analizar</h2>
          <ul className="flex flex-col gap-2.5 max-h-80 overflow-y-auto">
            {noAnalizables.map((n) => (
              <li key={n.ruta} className="flex flex-col gap-0.5 pl-3 border-l-3 border-[#b42318] text-[13px]">
                <span className="font-mono break-all">{n.ruta}</span>
                <span className="text-[#8a1c12]">{n.motivo}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </aside>
  )
}
