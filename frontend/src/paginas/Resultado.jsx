import { useCallback, useEffect, useState } from 'react'
import EditorPlantUML from '../componentes/EditorPlantUML.jsx'
import ListaElementos from '../componentes/ListaElementos.jsx'
import Resumen from '../componentes/Resumen.jsx'
import Versiones from '../componentes/Versiones.jsx'
import VisorDiagrama from '../componentes/VisorDiagrama.jsx'
import { listarVersiones, obtenerAnalisis } from '../servicios/api.js'

const TIPOS = { contexto: 'Contexto', contenedor: 'Contenedor' }

/** RF-13 y RF-14: resumen, diagramas, edición, versiones y elementos. */
export default function Resultado({ id }) {
  const [analisis, setAnalisis] = useState(null)
  const [tipo, setTipo] = useState('contexto')
  const [datos, setDatos] = useState({ id: null, tipo: null, lista: [] })
  const [numero, setNumero] = useState(null)
  const [error, setError] = useState(null)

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

  return (
    <div className="space-y-6">
      <Resumen analisis={analisis} />
      <section className="bg-white rounded-lg shadow p-4 space-y-4">
        <div className="flex gap-2">
          {Object.entries(TIPOS).map(([clave, texto]) => (
            <button key={clave} onClick={() => setTipo(clave)}
              className={`px-3 py-1 rounded ${tipo === clave ? 'bg-blue-700 text-white' : 'bg-slate-100'}`}>
              {texto}
            </button>
          ))}
        </div>
        <VisorDiagrama id={id} tipo={tipo} version={version} />
        <Versiones versiones={versiones} numero={version.numero} onElegir={setNumero} />
        <EditorPlantUML
          key={`${tipo}-${version.numero}`}
          id={id}
          tipo={tipo}
          codigo={version.codigo}
          onGuardado={actualizar}
        />
      </section>
      <ListaElementos elementos={analisis.elementos} />
    </div>
  )
}
