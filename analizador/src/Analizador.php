<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Error;
use PhpParser\NodeTraverser;
use PhpParser\NodeVisitor\NameResolver;
use PhpParser\NodeVisitor\ParentConnectingVisitor;
use PhpParser\Parser;
use PhpParser\ParserFactory;
use PhpParser\PhpVersion;

/**
 * Analiza cada archivo PHP sin ejecutarlo (RF-06) y devuelve los datos de la
 * Tabla 31. Los archivos que no se pueden analizar se informan aparte con
 * el motivo (RF-07). Los nombres se resuelven con su espacio de nombres
 * completo (NameResolver), lo que justifica el uso de PHP-Parser (2.4.1).
 */
final class Analizador
{
    private Parser $parser;

    public function __construct()
    {
        $this->parser = (new ParserFactory())->createForVersion(PhpVersion::fromComponents(8, 4));
    }

    /**
     * @param list<string> $rutas rutas relativas de los archivos PHP
     * @return array{archivos: list<array>, no_analizables: list<array{ruta: string, motivo: string}>}
     */
    public function analizar(string $carpeta, array $rutas): array
    {
        $resultado = ['archivos' => [], 'no_analizables' => []];
        foreach ($rutas as $ruta) {
            try {
                $resultado['archivos'][] = $this->analizarArchivo($carpeta, $ruta);
            } catch (Error $error) {
                $resultado['no_analizables'][] = [
                    'ruta' => $ruta,
                    'motivo' => 'Error de sintaxis: ' . $error->getMessage(),
                ];
            } catch (\RuntimeException $error) {
                $resultado['no_analizables'][] = ['ruta' => $ruta, 'motivo' => $error->getMessage()];
            } catch (\Throwable $error) {
                // Un archivo con un caso no previsto no impide analizar los demás (RF-07).
                $resultado['no_analizables'][] = [
                    'ruta' => $ruta,
                    'motivo' => 'Error al analizar: ' . $error->getMessage(),
                ];
            }
        }
        return $resultado;
    }

    public function analizarArchivo(string $carpeta, string $ruta): array
    {
        $codigo = @file_get_contents($carpeta . '/' . $ruta);
        if ($codigo === false) {
            throw new \RuntimeException('No se pudo leer el archivo.');
        }
        $arbol = $this->parser->parse($codigo) ?? [];
        $visitantes = [
            new VisitanteClases(), new VisitanteLlamadas(), new VisitanteCadenas(), new VisitanteRutas(),
            new VisitanteConfig(str_starts_with($ruta, 'config/')),
        ];
        $recorrido = new NodeTraverser(new NameResolver(), new ParentConnectingVisitor());
        $recorrido->traverse($arbol);
        $recorrido = new NodeTraverser(...$visitantes);
        $recorrido->traverse($arbol);
        $datos = ['ruta' => $ruta];
        foreach ($visitantes as $visitante) {
            $datos += $visitante->datos;
        }
        $datos['nombres'] = array_keys($datos['nombres']);
        return $datos;
    }
}
