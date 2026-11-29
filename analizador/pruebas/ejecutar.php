<?php

declare(strict_types=1);

// Pruebas del ciclo C2. Uso: php pruebas/ejecutar.php
require __DIR__ . '/../vendor/autoload.php';

use Analizador\Analizador;

$fallas = 0;
function comprobar(string $caso, bool $condicion): void
{
    global $fallas;
    echo ($condicion ? 'ok   ' : 'FALLA') . " $caso\n";
    $fallas += $condicion ? 0 : 1;
}

$carpeta = __DIR__ . '/ejemplo';
$r = (new Analizador())->analizar($carpeta, [
    'app/Services/Slack/SlackCliente.php', 'app/Notifications/Alerta.php', 'app/Jobs/Conectar.php',
    'config/services.php', 'config/database.php', 'routes/web.php', 'bootstrap/app.php', 'app/Roto.php',
    'app/Enums/Grupo.php',
]);
$a = [];
foreach ($r['archivos'] as $archivo) {
    $a[$archivo['ruta']] = $archivo;
}
$slack = $a['app/Services/Slack/SlackCliente.php'];
$nombres = array_column($slack['llamadas'], 'nombre');

$ok = in_array('Illuminate\Support\Facades\Http::post', $nombres, true);
comprobar('CP-01 nombre resuelto de la fachada Http', $ok);
comprobar('CP-02 llamada a ldap_connect', in_array('ldap_connect', $nombres, true));
$ok = ($slack['config'][0]['clave'] ?? '') === 'services.slack.webhook_url'
    && $slack['config'][0]['metodo'] === 'enviar';
comprobar('CP-03 clave leída con config()', $ok);
$cadenas = array_column($slack['cadenas'], null, 'valor');
comprobar('CP-04 URL en propiedad', ($cadenas['https://slack.com/api']['variable'] ?? '') === 'baseUrl');
$ok = ($cadenas['https://hooks.slack.com/services/x']['llamada'] ?? '') === 'Illuminate\Support\Facades\Http::post';
comprobar('CP-05 URL como argumento de la llamada HTTP', $ok);
$ok = ($cadenas['https://hub.docker.com/v2/repositories/{$repo}/tags']['variable'] ?? '') === 'url';
comprobar('CP-06 URL con una variable', $ok);
comprobar('CP-07 nombres usados', in_array('Illuminate\Support\Facades\Http', $slack['nombres'], true));

$alerta = $a['app/Notifications/Alerta.php']['clases'][0];
$ok = $alerta['hereda'] === 'Illuminate\Notifications\Notification'
    && $alerta['implementa'] === ['Illuminate\Contracts\Queue\ShouldQueue']
    && $alerta['metodos'] === ['toSlack', 'toMail'];
comprobar('CP-08 herencia e interfaces', $ok);

$conectar = $a['app/Jobs/Conectar.php'];
$ok = count(array_filter($conectar['cadenas'], fn ($c) => str_starts_with($c['valor'], 'ssh'))) === 1;
comprobar('CP-09 texto con ssh', $ok);
$set = array_values(array_filter($conectar['llamadas'], fn ($l) => $l['nombre'] === '->config->set'));
comprobar('CP-10 set de database.connections', ($set[0]['argumento'] ?? '') === 'database.connections.');

$services = $a['config/services.php'];
$ok = array_keys($services['arreglo']) === ['slack', 'postmark']
    && $services['arreglo']['slack']['url'] === ['env' => 'SLACK_URL', 'defecto' => 'https://slack.com/api'];
comprobar('CP-11 arreglo de config/services.php', $ok);
$ok = $a['config/database.php']['env'] === [['clave' => 'DB_CONNECTION', 'defecto' => 'sqlite', 'linea' => 3]];
comprobar('CP-12 env() con valor por defecto', $ok);

$rutas = $a['routes/web.php']['rutas'];
$grupos = array_values(array_filter($rutas, fn ($x) => $x['tipo'] === 'grupo'));
$ok = $grupos[0]['middleware'] === ['auth', 'role:cocina'] && $grupos[0]['prefijo'] === 'cocina';
comprobar('CP-13 grupo con middleware y prefijo', $ok);
$ok = $grupos[1]['middleware'] === ['can:admin'] && $grupos[1]['heredado'] === ['auth', 'role:cocina'];
comprobar('CP-14 grupo anidado hereda middleware', $ok);
$ok = $grupos[2]['middleware'] === ['web', 'App\Http\Middleware\AdminAuthenticate']
    && $grupos[2]['prefijo'] === 'admin';
comprobar('CP-15 Route::group con clase de middleware', $ok);
$registros = array_values(array_filter($a['bootstrap/app.php']['rutas'], fn ($x) => $x['tipo'] === 'registro'));
$esperado = ['web' => 'routes/web.php', 'api' => 'routes/api.php', 'commands' => 'routes/console.php'];
$ok = array_column($registros, 'archivo', 'grupo') === $esperado;
comprobar('CP-16 withRouting web: y api:', $ok);

$ok = count($r['no_analizables']) === 1 && $r['no_analizables'][0]['ruta'] === 'app/Roto.php';
comprobar('CP-17 archivo con error de sintaxis (RF-07)', $ok);
$ok = ($a['app/Enums/Grupo.php']['clases'][0]['casos'] ?? []) === ['WEB' => 'web'];
comprobar('CP-18 casos de una enumeración', $ok);
$ultimo = array_values(array_filter($rutas, fn ($x) => $x['tipo'] === 'grupo'));
$ok = end($ultimo)['middleware'] === ['App\\Enums\\Grupo::WEB->value'];
comprobar('CP-19 middleware dado por un caso de enumeración', $ok);

// Un error inesperado en un archivo no impide analizar los demás (RF-07).
$analizador = new Analizador();
$falla = new class implements \PhpParser\Parser {
    public function parse(string $code, ?\PhpParser\ErrorHandler $errorHandler = null): ?array
    {
        throw new \TypeError('caso no previsto');
    }

    public function getTokens(): array
    {
        return [];
    }
};
(new ReflectionProperty(Analizador::class, 'parser'))->setValue($analizador, $falla);
$s = $analizador->analizar($carpeta, ['routes/web.php']);
$ok = count($s['no_analizables']) === 1 && str_contains($s['no_analizables'][0]['motivo'], 'caso no previsto');
comprobar('CP-20 error inesperado en un archivo (RF-07)', $ok);

echo $fallas === 0 ? "\nTodas las pruebas pasaron\n" : "\n$fallas pruebas fallaron\n";
exit($fallas === 0 ? 0 : 1);
