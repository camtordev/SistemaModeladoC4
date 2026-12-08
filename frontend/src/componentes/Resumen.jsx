/** RF-14: nombre del proyecto, versiones declaradas, archivos y advertencias. */
export default function Resumen({ analisis }) {
  const dato = (titulo, valor) => (
    <div><dt className="text-xs text-slate-500">{titulo}</dt><dd className="font-medium">{valor ?? '—'}</dd></div>
  )
  return (
    <section className="bg-white rounded-lg shadow p-4 space-y-3">
      <h2 className="text-lg font-medium">{analisis.nombre_proyecto}</h2>
      <dl className="grid grid-cols-2 md:grid-cols-5 gap-3 text-sm">
        {dato('Laravel', analisis.version_laravel)}
        {dato('PHP', analisis.version_php)}
        {dato('Archivos analizados', analisis.archivos_analizados)}
        {dato('No analizables', analisis.no_analizables.length)}
        {dato('Versión de las reglas', analisis.version_reglas)}
      </dl>
      {analisis.advertencias.map((a) => <p key={a} className="text-sm text-amber-700">⚠ {a}</p>)}
      {analisis.no_analizables.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer text-slate-600">Archivos que no se pudieron analizar (RF-07)</summary>
          <ul className="list-disc ml-6">
            {analisis.no_analizables.map((n) => <li key={n.ruta}>{n.ruta}: {n.motivo}</li>)}
          </ul>
        </details>
      )}
    </section>
  )
}
