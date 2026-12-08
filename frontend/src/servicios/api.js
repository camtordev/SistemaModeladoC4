// Llamadas a los servicios web del backend (Tabla 35).
const BASE = '/api'

async function leer(respuesta) {
  const datos = await respuesta.json().catch(() => ({}))
  if (!respuesta.ok) {
    // FastAPI devuelve detail como lista de {msg} cuando la solicitud no cumple el formato esperado.
    const detalle = Array.isArray(datos.detail) ? datos.detail.map((d) => d.msg).join('. ') : datos.detail
    const error = new Error(detalle || datos.error || `Error ${respuesta.status}`)
    error.datos = datos
    throw error
  }
  return datos
}

/** RF-01: envía los archivos con su ruta relativa dentro de la carpeta. */
export async function enviarProyecto(archivos) {
  const formulario = new FormData()
  for (const archivo of archivos) {
    formulario.append('archivos', archivo, archivo.webkitRelativePath || archivo.name)
  }
  return leer(await fetch(`${BASE}/analisis`, { method: 'POST', body: formulario }))
}

export async function listarAnalisis() {
  return leer(await fetch(`${BASE}/analisis`))
}

export async function obtenerAnalisis(id) {
  return leer(await fetch(`${BASE}/analisis/${id}`))
}

export async function listarVersiones(id, tipo) {
  return leer(await fetch(`${BASE}/analisis/${id}/diagramas/${tipo}/versiones`))
}

/** RF-16 y RF-17: si el código tiene errores, la promesa se rechaza con el mensaje y la línea. */
export async function guardarVersion(id, tipo, codigo) {
  return leer(await fetch(`${BASE}/analisis/${id}/diagramas/${tipo}/versiones`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ codigo }),
  }))
}

/** RF-15: dirección de descarga del SVG o del código PlantUML. */
export function urlDescarga(id, tipo, numero, formato) {
  return `${BASE}/analisis/${id}/diagramas/${tipo}/versiones/${numero}/${formato}`
}
