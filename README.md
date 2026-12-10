# Modelador C4

Genera los diagramas C4 de Contexto y de Contenedor de un proyecto Laravel 12 a partir de su código fuente. El código se lee sin ejecutarlo ni modificarlo.

## Inicializar

Solo se necesita [Docker](https://www.docker.com/) con Docker Compose. La primera vez requiere internet para descargar las imágenes y las dependencias.

```
git clone https://github.com/camtordev/SistemaModeladoC4.git
cd SistemaModeladoC4
docker compose up --build
```

Abrir http://localhost:5173.

| Acción | Comando |
|---|---|
| Ejecutar en segundo plano | `docker compose up --build -d` |
| Ver los mensajes del backend | `docker compose logs -f backend` |
| Detener (conserva el historial) | `docker compose down` |
| Detener y borrar el historial | `docker compose down -v` |

## Uso

1. En **Nuevo análisis**, elegir la carpeta raíz de un proyecto Laravel, sin comprimir.
2. Pulsar **Analizar proyecto**.
3. Revisar los diagramas de Contexto y de Contenedor, y ver de dónde sale cada elemento.
4. Si hace falta, editar el código PlantUML. Cada cambio se guarda como una versión nueva.
5. Descargar el diagrama en SVG o su código PlantUML.

Los análisis anteriores quedan en **Historial**.

## Cómo funciona

1. La interfaz selecciona los archivos analizables (PHP, `composer.json`, `package.json`, `vite.config.*`, `.env` y `.env.example`) y los envía al backend. No envía `vendor`, `node_modules` ni `tests`.
2. El backend valida el proyecto (máximo 50 MB), lee las versiones de Laravel y PHP y guarda los archivos en una carpeta temporal.
3. El analizador recorre el código PHP y devuelve clases, llamadas, rutas y configuración.
4. El backend aplica las reglas de identificación para reconocer el sistema, las personas, los sistemas externos y los contenedores, y registra la evidencia de cada uno.
5. Con esos elementos genera el código PlantUML, que el generador convierte en SVG.
6. El análisis se guarda en PostgreSQL y la carpeta temporal se borra.

De los archivos `.env` solo se leen las claves permitidas, y no se guardan en disco. El catálogo de paquetes y las listas que usan las reglas están en `backend/reglas/reglas.json`, que se puede ampliar sin modificar el código.

## Servicios

| Servicio | Carpeta | Tecnología | Puerto |
|---|---|---|---|
| interfaz | `frontend` | React, Vite y Tailwind CSS | 5173 |
| backend | `backend` | Python y FastAPI | 8000 |
| analizador | `analizador` | PHP y PHP-Parser | interno |
| generador | imagen `plantuml/plantuml-server` | PlantUML | interno |
| base_de_datos | `base_de_datos` | PostgreSQL | interno |

La documentación de la API está en http://localhost:8000/docs.
