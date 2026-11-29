<?php

declare(strict_types=1);

/**
 * Servicio POST /analizar (4.4.7). Recibe la carpeta temporal y la lista de
 * archivos PHP, y devuelve los datos de la Tabla 31 en JSON.
 */

require __DIR__ . '/../vendor/autoload.php';

use Analizador\Analizador;

function responder(int $codigo, array $datos): void
{
    http_response_code($codigo);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($datos, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
}

/** La carpeta debe estar dentro de la carpeta temporal compartida y las rutas no pueden salir de ella. */
function leerSolicitud(string $base): array
{
    $solicitud = json_decode((string) file_get_contents('php://input'), true);
    $carpeta = is_array($solicitud) ? realpath((string) ($solicitud['carpeta'] ?? '')) : false;
    $base = realpath($base);
    if ($carpeta === false || $base === false || !str_starts_with($carpeta . '/', $base . '/')) {
        throw new InvalidArgumentException('La carpeta no está dentro de la carpeta temporal.');
    }
    $rutas = array_values(array_filter((array) ($solicitud['archivos'] ?? []),
        fn ($r) => is_string($r) && !str_starts_with($r, '/') && !in_array('..', explode('/', $r), true)));
    return [$carpeta, $rutas];
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST' || parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH) !== '/analizar') {
    responder(404, ['error' => 'Servicio no encontrado.']);
    return;
}
try {
    [$carpeta, $rutas] = leerSolicitud(getenv('CARPETA_TEMPORAL') ?: '/datos/temporal');
    responder(200, (new Analizador())->analizar($carpeta, $rutas));
} catch (InvalidArgumentException $error) {
    responder(400, ['error' => $error->getMessage()]);
} catch (Throwable $error) {
    responder(500, ['error' => 'El analizador falló: ' . $error->getMessage()]);
}
