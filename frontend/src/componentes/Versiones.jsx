/** RF-18: lista de versiones; al elegir una se muestra su diagrama. */
export default function Versiones({ versiones, numero, onElegir }) {
  return (
    <div className="flex flex-wrap gap-2 text-sm items-center">
      <span className="text-slate-600">Versiones:</span>
      {versiones.map((v) => (
        <button key={v.numero} onClick={() => onElegir(v.numero)}
          title={`${v.origen}, ${new Date(v.fecha).toLocaleString()}`}
          className={`px-2 py-0.5 rounded border ${v.numero === numero ? 'bg-blue-700 text-white' : 'bg-white'}`}>
          {v.numero} {v.origen === 'editado' ? '✎' : ''}
        </button>
      ))}
    </div>
  )
}
