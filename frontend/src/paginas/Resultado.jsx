import { useCallback, useEffect, useState } from 'react'
import EditorPlantUML from '../componentes/EditorPlantUML.jsx'
import ListaElementos from '../componentes/ListaElementos.jsx'
import Resumen from '../componentes/Resumen.jsx'
import Versiones from '../componentes/Versiones.jsx'
import VisorDiagrama from '../componentes/VisorDiagrama.jsx'
import { listarVersiones, obtenerAnalisis, urlDescarga } from '../servicios/api.js'

const TIPOS = { contexto: 'Contexto', contenedor: 'Contenedor' }

function IconoDescarga() {
  return (
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 4v11M7 10l5 5 5-5M5 20h14" />
    </svg>
  )
}

/** RF-13 y RF-14: resumen, diagramas, edición, versiones y elementos. */
export default function Resultado({ id }) {
  const [analisis, setAnalisis] = useState(null)
  const [tipo, setTipo] = useState('contexto')
  const [datos, setDatos] = useState({ id: null, tipo: null, lista: [] })
  const [numero, setNumero] = useState(null)
  const [error, setError] = useState(null)
  const [vista, setVista] = useState('diagrama')

  useEffect(() => {
    let vigente = true
    obtenerAnalisis(id).then((a) => vigente && setAnalisis(a)).catch((e) => vigente && setError(e.message))
    return () => { vigente = false }
  }, [id])

  const actualizar = useCallback(async () => {
    const lista = await listarVersiones(id, tipo)
    setDatos({ id, tipo, lista })
    setNumero(lista[lista.length - 1].numero)
  }, [id, tipo])

  useEffect(() => {
    let vigente = true
    listarVersiones(id, tipo)
      .then((lista) => {
        if (!vigente) return
        setDatos({ id, tipo, lista })
        setNumero(lista[lista.length - 1].numero)
      })
      .catch((e) => vigente && setError(e.message))
    return () => { vigente = false }
  }, [id, tipo])

  const versiones = datos.id === id && datos.tipo === tipo ? datos.lista : []
  if (error) return <p className="text-red-700">{error}</p>
  if (!analisis || analisis.id !== id || !versiones.length) return <p>Cargando…</p>
  const version = versiones.find((v) => v.numero === numero) || versiones[versiones.length - 1]

  const ruta = (actual) => (
    <nav aria-label="Ruta" className="text-sm text-suave">
      <button onClick={() => setVista('diagrama')} className="font-mono underline text-[#0d569c]">
        {analisis.nombre_proyecto}
      </button> / {actual}
    </nav>
  )

  return (
    <>
      {vista === 'diagrama' && (
        <>
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="flex flex-col gap-2 min-w-0">
              <h1 className="titulo font-mono break-all">{analisis.nombre_proyecto}</h1>
              <p className="text-[15px] text-suave">
                Analizado el {new Date(analisis.fecha).toLocaleString('es', { dateStyle: 'long', timeStyle: 'short' })}.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <a className="btn" href={urlDescarga(id, tipo, version.numero, 'svg')}>
                <IconoDescarga />Descargar SVG
              </a>
              <a className="btn" href={urlDescarga(id, tipo, version.numero, 'puml')}>
                <IconoDescarga />Descargar código PlantUML
              </a>
              <button className="btn btn-p" onClick={() => setVista('editor')}>Editar código</button>
            </div>
          </div>

          <div className="flex flex-wrap gap-8 items-start">
            <section className="flex-[999_1_600px] min-w-0 flex flex-col gap-3.5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="seg" role="tablist" aria-label="Nivel del diagrama">
                  {Object.entries(TIPOS).map(([clave, texto]) => (
                    <button key={clave} role="tab" aria-selected={tipo === clave} onClick={() => setTipo(clave)}>
                      {texto}
                    </button>
                  ))}
                </div>
                <button onClick={() => setVista('elementos')}
                  className="min-h-11 text-sm font-semibold underline text-[#0d569c]">
                  Ver de dónde sale cada elemento
                </button>
              </div>
              <VisorDiagrama tipo={tipo} version={version}>
                <table className="rotulo self-end" aria-label="Rótulo del diagrama">
                  <tbody>
                    <tr><th scope="row">Proyecto</th><td className="font-mono">{analisis.nombre_proyecto}</td></tr>
                    <tr><th scope="row">Nivel</th><td>{tipo === 'contexto' ? 1 : 2}. {TIPOS[tipo]}</td></tr>
                    <tr>
                      <th scope="row">Versión</th>
                      <td>{version.numero}, {version.origen === 'editado' ? 'editada' : 'generada'}</td>
                    </tr>
                    <tr><th scope="row">Fecha</th><td>{new Date(version.fecha).toLocaleDateString('es')}</td></tr>
                  </tbody>
                </table>
              </VisorDiagrama>
            </section>
            <Resumen analisis={analisis} />
          </div>
        </>
      )}

      {vista === 'elementos' && (
        <>
          {ruta('Elementos')}
          <ListaElementos elementos={analisis.elementos} />
        </>
      )}

      {/* El editor se oculta sin desmontarse para no perder lo escrito. */}
      <div hidden={vista !== 'editor'} className={vista === 'editor' ? 'flex flex-col gap-6' : undefined}>
        {ruta(`Editar diagrama de ${TIPOS[tipo]}`)}
        <EditorPlantUML
          key={`${tipo}-${version.numero}`}
          id={id}
          tipo={tipo}
          codigo={version.codigo}
          onGuardado={actualizar}
          versiones={<Versiones versiones={versiones} numero={version.numero} onElegir={setNumero} />}
          previa={(
            <>
              <h2 className="text-[15px] font-semibold">Vista previa de la versión {version.numero}</h2>
              <VisorDiagrama tipo={tipo} version={version} />
            </>
          )}
        />
      </div>
    </>
  )
}
