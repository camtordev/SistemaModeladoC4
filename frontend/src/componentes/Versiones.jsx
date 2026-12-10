const fecha = (v) => new Date(v.fecha).toLocaleString('es', {
  day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit',
})

/** RF-18: lista de versiones; al elegir una se muestra su diagrama. */
export default function Versiones({ versiones, numero, onElegir }) {
  const actual = versiones[versiones.length - 1].numero
  return (
    <div className="flex flex-col gap-1">
      <h2 className="px-3 pt-1.5 pb-2.5 text-[15px] font-semibold">Versiones</h2>
      {[...versiones].reverse().map((v) => (
        <button key={v.numero} onClick={() => onElegir(v.numero)} aria-current={v.numero === numero || undefined}
          className={`flex flex-col gap-0.5 px-3 py-2.5 rounded-md text-left ${v.numero === numero
            ? 'bg-[#e3eef9] shadow-[inset_3px_0_0_#1168bd]' : 'hover:bg-[#eef2f6]'}`}>
          <span className={`text-sm font-semibold ${v.numero === numero ? 'text-marca-oscura' : ''}`}>
            Versión {v.numero}{v.numero === actual ? ', la actual' : ''}
          </span>
          <span className="text-[13px] text-suave">
            {v.origen === 'editado' ? 'Editada' : 'Generada'} el {fecha(v)}
          </span>
        </button>
      ))}
    </div>
  )
}
