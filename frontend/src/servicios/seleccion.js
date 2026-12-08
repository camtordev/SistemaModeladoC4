// Paso 1 de la Tabla 30: la interfaz envía solo los archivos analizables, con
// el mismo criterio que el backend (app/carga/seleccion.py, RF-04), para no
// superar el límite de archivos del formulario (4.4.2).

const CARPETAS_EXCLUIDAS = ['vendor', 'node_modules', 'tests']
const ARCHIVOS_RAIZ = ['composer.json', 'package.json', '.env', '.env.example']
const COMPRIMIDOS = /\.(zip|rar|7z|tar|gz|tgz|bz2|xz)$/i

/** Ruta sin la carpeta cargada: "tienda/app/A.php" -> "app/A.php". */
function rutaInterna(ruta) {
  const partes = ruta.split('/')
  return partes.length > 1 ? partes.slice(1).join('/') : ruta
}

export function esAnalizable(ruta) {
  const interna = rutaInterna(ruta)
  const carpetas = interna.toLowerCase().split('/').slice(0, -1)
  if (carpetas.some((c) => CARPETAS_EXCLUIDAS.includes(c))) return false
  const minuscula = interna.toLowerCase()
  // storage y bootstrap/cache solo se excluyen en la raíz: app/Services/Storage es código propio.
  if (minuscula.startsWith('storage/') || minuscula.startsWith('bootstrap/cache/')) return false
  if (interna.toLowerCase().endsWith('.php')) return true
  if (interna.includes('/')) return false
  return ARCHIVOS_RAIZ.includes(interna) || interna.startsWith('vite.config.')
}

/** RF-01: un archivo comprimido seleccionado en lugar de una carpeta. */
export function esComprimido(archivo) {
  return !archivo.webkitRelativePath && COMPRIMIDOS.test(archivo.name)
}

export function filtrarArchivos(archivos) {
  return archivos.filter((a) => esAnalizable(a.webkitRelativePath || a.name))
}
