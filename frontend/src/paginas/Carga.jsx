import { useState } from 'react'
import { enviarProyecto } from '../servicios/api.js'
import { esComprimido, filtrarArchivos } from '../servicios/seleccion.js'

const TAMANO_MAXIMO = 50 // MB, RF-02

/** Cantidad por tipo de archivo, solo para mostrarla antes de analizar. */
function contarPorTipo(archivos) {
  const conteo = new Map()
  for (const archivo of archivos) {
    const nombre = archivo.name.toLowerCase()
    let tipo = archivo.name
    if (nombre.endsWith('.blade.php')) tipo = 'Vistas Blade'
    else if (nombre.startsWith('vite.config.')) tipo = archivo.name
    else if (nombre.endsWith('.php')) tipo = 'PHP'
    conteo.set(tipo, (conteo.get(tipo) || 0) + 1)
  }
  const orden = (tipo) => (tipo === 'PHP' ? 0 : tipo === 'Vistas Blade' ? 1 : 2)
  return [...conteo].sort(([a], [b]) => orden(a) - orden(b) || a.localeCompare(b))
}

function Comprobacion({ correcta, children }) {
  return (
    <div className="flex gap-3 items-start px-5 py-3.5 border-b border-linea last:border-b-0 text-sm">
      <svg role="img" aria-label={correcta ? 'Correcto' : 'Advertencia'} width="20" height="20"
        viewBox="0 0 24 24" fill="none" stroke={correcta ? '#1a7a4c' : '#7a4f00'} strokeWidth="2.2"
        strokeLinecap="round" strokeLinejoin="round" className="flex-none">
        <path d={correcta ? 'M5 12l5 5 9-10' : 'M12 3l10 18H2zM12 10v5M12 18v.5'} />
      </svg>
      <div className="flex-1 flex flex-col gap-2">{children}</div>
    </div>
  )
}

/** RF-01: selección de la carpeta del proyecto y envío al backend. */
export default function Carga({ onAnalizado }) {
  const [archivos, setArchivos] = useState([])
  const [estado, setEstado] = useState({ cargando: false, error: null })

  const seleccionar = (evento) => {
    const todos = Array.from(evento.target.files)
    if (todos.some(esComprimido)) {
      setEstado({ cargando: false, error: 'Seleccione la carpeta del proyecto sin comprimir.' })
      setArchivos([])
      return
    }
    setEstado({ cargando: false, error: null })
    setArchivos(filtrarArchivos(todos))
  }

  const analizar = async () => {
    setEstado({ cargando: true, error: null })
    try {
      const { id } = await enviarProyecto(archivos)
      onAnalizado(id)
    } catch (error) {
      setEstado({ cargando: false, error: error.message })
    }
  }

  const php = archivos.filter((a) => a.name.toLowerCase().endsWith('.php')).length
  const megas = archivos.reduce((suma, a) => suma + a.size, 0) / (1024 * 1024)
  const tamano = megas.toLocaleString('es', { maximumFractionDigits: 1 })
  const carpeta = archivos[0]?.webkitRelativePath?.split('/')[0]

  return (
    <>
      <div className="flex flex-col gap-2 max-w-2xl">
        <h1 className="titulo">Nuevo análisis</h1>
        <p className="text-base text-suave">
          Elige la carpeta raíz de un proyecto Laravel. El código se lee sin ejecutarlo ni modificarlo.
        </p>
      </div>

      <div className="flex flex-wrap gap-10 items-start">
        <section className="flex-[999_1_480px] min-w-0 flex flex-col gap-7">
          <div className="relative flex flex-col items-center gap-3.5 px-6 py-12 bg-white text-center
            border-2 border-dashed border-[#9aa4af] rounded-[10px] focus-within:border-marca">
            <svg aria-hidden="true" width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#1168bd"
              strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
              <path d="M12 10v6M9 13l3-3 3 3" />
            </svg>
            <p className="text-[17px] font-semibold">Arrastra aquí la carpeta del proyecto</p>
            <span className="btn">Elegir carpeta</span>
            <p className="text-[13px] text-suave">
              Solo carpetas sin comprimir. Un .zip, .rar, .7z o .tar.gz se rechaza.
            </p>
            {/* El campo cubre toda la zona: así recibe el clic y también la carpeta arrastrada. */}
            <input id="carpeta" type="file" webkitdirectory="" multiple onChange={seleccionar}
              aria-label="Elegir carpeta" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer" />
          </div>

          {estado.error && (
            <p role="alert" className="px-3.5 py-3 text-sm rounded-md bg-[#fdecea] text-[#8a1c12]
              border border-[#f3b8b1]">{estado.error}</p>
          )}

          {archivos.length > 0 && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 pb-5 border-b border-borde">
                <div className="flex flex-col gap-0.5">
                  <span className="text-[13px] text-suave">Carpeta elegida</span>
                  <span className="text-base font-semibold font-mono break-all">
                    {carpeta ? `${carpeta}/` : '—'}
                  </span>
                </div>
                <label htmlFor="carpeta" className="btn">Cambiar carpeta</label>
              </div>

              <div className="flex flex-col gap-2">
                <h2 className="text-lg font-semibold">Archivos que se van a analizar</h2>
                <p className="mb-2 text-sm text-suave">El resto (imágenes, vendor, node_modules) no se lee.</p>
                <table className="tabla-simple">
                  <thead>
                    <tr><th scope="col">Tipo de archivo</th><th scope="col">Cantidad</th></tr>
                  </thead>
                  <tbody>
                    {contarPorTipo(archivos).map(([tipo, cantidad]) => (
                      <tr key={tipo}>
                        <td className={tipo.includes('.') ? 'font-mono text-[13px]' : ''}>{tipo}</td>
                        <td>{cantidad}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr><th scope="row">Total</th><td>{archivos.length} archivos, {tamano} MB</td></tr>
                  </tfoot>
                </table>
              </div>
            </>
          )}
        </section>

        <aside className="flex-[1_1_300px] min-w-0 flex flex-col gap-6">
          {archivos.length > 0 && (
            <div className="tarjeta">
              <h2 className="px-5 py-4 text-base font-semibold border-b border-linea">Comprobaciones</h2>
              <Comprobacion correcta>La carpeta no está comprimida</Comprobacion>
              <Comprobacion correcta={php > 0}>Hay {php} archivos PHP</Comprobacion>
              <Comprobacion correcta={megas <= TAMANO_MAXIMO}>
                <span>{tamano} MB de un máximo de {TAMANO_MAXIMO} MB</span>
                <div aria-hidden="true" className="h-1.5 rounded-sm bg-linea overflow-hidden">
                  <div className="h-full bg-marca"
                    style={{ width: `${Math.min(100, megas / TAMANO_MAXIMO * 100)}%` }} />
                </div>
              </Comprobacion>
            </div>
          )}

          <p className="text-[13px] text-suave">
            Al terminar, los archivos se borran. Del .env solo se leen las claves permitidas.
          </p>
          <button onClick={analizar} disabled={!archivos.length || estado.cargando}
            className="btn btn-p min-h-12 text-[15px]">
            {estado.cargando ? 'Analizando…' : 'Analizar proyecto'}
          </button>
        </aside>
      </div>
    </>
  )
}
