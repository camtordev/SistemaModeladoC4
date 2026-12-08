import { describe, expect, it } from 'vitest'
import { esAnalizable, esComprimido, filtrarArchivos } from '../src/servicios/seleccion.js'

// Mismos casos que la prueba del backend (pruebas/test_c1_carga.py), para que
// la interfaz y el backend seleccionen los mismos archivos (RF-04).
describe('selección de archivos', () => {
  it('conserva PHP, vistas Blade y los archivos de la raíz', () => {
    expect(esAnalizable('tienda/app/Models/User.php')).toBe(true)
    expect(esAnalizable('tienda/resources/views/inicio.blade.php')).toBe(true)
    expect(esAnalizable('tienda/composer.json')).toBe(true)
    expect(esAnalizable('tienda/vite.config.ts')).toBe(true)
  })
  it('descarta dependencias, pruebas y archivos generados', () => {
    expect(esAnalizable('tienda/vendor/laravel/framework/src/X.php')).toBe(false)
    expect(esAnalizable('tienda/node_modules/x/index.js')).toBe(false)
    expect(esAnalizable('tienda/Tests/Feature/UnoTest.php')).toBe(false)
    expect(esAnalizable('tienda/storage/framework/views/a.php')).toBe(false)
    expect(esAnalizable('tienda/bootstrap/cache/services.php')).toBe(false)
    expect(esAnalizable('tienda/frontend/package.json')).toBe(false)
  })
  it('solo excluye storage y bootstrap/cache en la raíz del proyecto', () => {
    expect(esAnalizable('tienda/app/Livewire/Storage/Show.php')).toBe(true)
    expect(esAnalizable('tienda/app/Services/Storage/StoredFiles.php')).toBe(true)
    expect(esAnalizable('tienda/Storage/framework/a.php')).toBe(false)
  })
  it('detecta un comprimido seleccionado sin carpeta', () => {
    expect(esComprimido({ name: 'tienda.zip', webkitRelativePath: '' })).toBe(true)
    expect(esComprimido({ name: 'datos.zip', webkitRelativePath: 'tienda/datos.zip' })).toBe(false)
  })
  it('filtra una lista de archivos', () => {
    const rutas = ['p/app/A.php', 'p/vendor/b.php', 'p/logo.png']
    const archivos = rutas.map((r) => ({ name: r.split('/').pop(), webkitRelativePath: r }))
    expect(filtrarArchivos(archivos).map((a) => a.webkitRelativePath)).toEqual(['p/app/A.php'])
  })
})
