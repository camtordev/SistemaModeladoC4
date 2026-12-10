import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'

const PASO = 1.25
const limitar = (zoom) => Math.min(4, Math.max(0.1, zoom))

/** RF-13: muestra el SVG como imagen, sin ejecutar su contenido. Permite acercar y ver en pantalla completa. */
export default function VisorDiagrama({ tipo, version, children }) {
  const fuente = useMemo(() => `data:image/svg+xml;charset=utf-8,${encodeURIComponent(version.svg)}`, [version.svg])
  const [zoom, setZoom] = useState(1)
  const [tamano, setTamano] = useState(null)
  const [completa, setCompleta] = useState(false)
  const hoja = useRef(null)
  const area = useRef(null)
  const imagen = useRef(null)
  const ancla = useRef(null)
  const arrastre = useRef(null)

  /* Acerca o aleja manteniendo fijo el punto indicado; sin punto, el centro del área visible. */
  const acercar = useCallback((factor, punto) => {
    const marco = area.current.getBoundingClientRect()
    const dibujo = imagen.current.getBoundingClientRect()
    const x = punto?.x ?? marco.left + marco.width / 2
    const y = punto?.y ?? marco.top + marco.height / 2
    ancla.current = { x, y, rx: (x - dibujo.left) / dibujo.width, ry: (y - dibujo.top) / dibujo.height }
    setZoom((actual) => limitar(actual * factor))
  }, [])

  useLayoutEffect(() => {
    if (!ancla.current) return
    const { x, y, rx, ry } = ancla.current
    const dibujo = imagen.current.getBoundingClientRect()
    area.current.scrollLeft += dibujo.left + rx * dibujo.width - x
    area.current.scrollTop += dibujo.top + ry * dibujo.height - y
    ancla.current = null
  }, [zoom])

  /* Ctrl + rueda. Se registra a mano porque React no deja cancelar el zoom del navegador. */
  useEffect(() => {
    const elemento = area.current
    const rueda = (evento) => {
      if (!evento.ctrlKey) return
      evento.preventDefault()
      acercar(evento.deltaY < 0 ? PASO : 1 / PASO, { x: evento.clientX, y: evento.clientY })
    }
    elemento.addEventListener('wheel', rueda, { passive: false })
    return () => elemento.removeEventListener('wheel', rueda)
  }, [acercar])

  useEffect(() => {
    const cambio = () => setCompleta(document.fullscreenElement === hoja.current)
    document.addEventListener('fullscreenchange', cambio)
    return () => document.removeEventListener('fullscreenchange', cambio)
  }, [])

  const ajustar = () => {
    if (!tamano) return
    const alto = completa ? area.current.clientHeight : window.innerHeight * 0.7
    setZoom(limitar(Math.min(area.current.clientWidth / tamano.ancho, alto / tamano.alto)))
  }

  const alternarPantalla = () => (completa ? document.exitFullscreen() : hoja.current.requestFullscreen())

  /* Arrastrar con el ratón para desplazarse; en pantallas táctiles ya funciona el desplazamiento nativo. */
  const empezar = (evento) => {
    if (evento.pointerType !== 'mouse' || evento.button !== 0) return
    arrastre.current = { x: evento.clientX, y: evento.clientY }
    evento.currentTarget.setPointerCapture(evento.pointerId)
  }
  const mover = (evento) => {
    if (!arrastre.current) return
    area.current.scrollLeft -= evento.clientX - arrastre.current.x
    area.current.scrollTop -= evento.clientY - arrastre.current.y
    arrastre.current = { x: evento.clientX, y: evento.clientY }
  }
  const soltar = () => { arrastre.current = null }

  return (
    <div ref={hoja} className={`hoja flex flex-col gap-4 ${completa ? 'p-4' : 'p-6'}`}>
      <div className="flex flex-wrap justify-end gap-2" role="toolbar" aria-label="Vista del diagrama">
        <button type="button" className="btn min-w-11" onClick={() => acercar(1 / PASO)} aria-label="Alejar">−</button>
        <button type="button" className="btn w-20 tabular-nums" onClick={() => setZoom(1)} title="Volver al 100 %">
          {Math.round(zoom * 100)} %
        </button>
        <button type="button" className="btn min-w-11" onClick={() => acercar(PASO)} aria-label="Acercar">+</button>
        <button type="button" className="btn" onClick={ajustar}>Ajustar</button>
        <button type="button" className="btn" onClick={alternarPantalla}>
          {completa ? 'Salir de pantalla completa' : 'Pantalla completa'}
        </button>
      </div>
      <div
        ref={area}
        className={`flex overflow-auto cursor-grab active:cursor-grabbing select-none
          ${completa ? 'flex-1 min-h-0' : 'max-h-[70vh]'}`}
        onPointerDown={empezar}
        onPointerMove={mover}
        onPointerUp={soltar}
        onPointerCancel={soltar}
      >
        <img
          ref={imagen}
          src={fuente}
          alt={`Diagrama de ${tipo}, versión ${version.numero}`}
          draggable={false}
          onLoad={(evento) => {
            setTamano({ ancho: evento.target.naturalWidth, alto: evento.target.naturalHeight })
            setZoom(1)
          }}
          style={tamano ? { width: tamano.ancho * zoom } : undefined}
          className="max-w-none shrink-0 m-auto"
        />
      </div>
      {children}
    </div>
  )
}
