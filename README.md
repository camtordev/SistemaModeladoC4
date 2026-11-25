# Modelador C4

Genera los diagramas C4 de Contexto y de Contenedor de un proyecto Laravel 12 a partir de su código fuente.

## Ejecutar

```
docker compose up --build
```

Abrir http://localhost:5173 y seleccionar la carpeta del proyecto.

| Servicio | Carpeta | Puerto |
|---|---|---|
| interfaz | frontend | 5173 |
| backend | backend | 8000 |
| analizador | analizador | interno (8080) |
| generador | imagen plantuml/plantuml-server | interno (8080) |
| base_de_datos | base_de_datos | interno (5432) |

## Pruebas

| Ciclo | Comando |
|---|---|
| C1, C3, C4, C5 (backend) | `cd backend && pip install -r requirements-dev.txt && python -m pytest pruebas` |
| C2 (analizador) | `cd analizador && composer install && php pruebas/ejecutar.php` |
| C6 (interfaz) | `cd frontend && npm ci && npm test && npm run lint && npm run build` |

Las pruebas del backend que necesitan el analizador, PostgreSQL o PlantUML se omiten si esos servicios no están disponibles:
- `URL_ANALIZADOR` (por defecto http://127.0.0.1:8081): `CARPETA_TEMPORAL=/tmp/pruebas-c4 php -S 127.0.0.1:8081 analizador/public/index.php`
- `URL_BASE_DATOS_PRUEBAS` (por defecto postgresql+psycopg://modelador:modelador@localhost:5432/modelador_pruebas): base con las tablas de `base_de_datos/esquema.sql`
- `URL_GENERADOR` (servidor de PlantUML) o `PLANTUML_JAR` (plantuml-1.2026.10.jar; por defecto backend/pruebas/plantuml.jar)

Las pruebas de C3 usan los datos de `backend/pruebas/proyectos/*.json`, generados con `python -m pruebas.proyectos.generar <carpeta> <nombre>`. Falta `restaurante.json`: se genera con el proyecto propio.
