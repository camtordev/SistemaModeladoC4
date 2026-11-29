<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;
use PhpParser\Node\Expr;

/**
 * Campo "rutas" de la Tabla 31 (R1-02, R1-03). Registra:
 * - grupo: Route::middleware(...)->prefix(...)->group(...) o Route::group([...]),
 *   con su middleware, el heredado de los grupos que lo contienen, su prefijo
 *   y el archivo de rutas que carga, si lo carga.
 * - registro: los archivos registrados como web: o api: en withRouting de
 *   bootstrap/app.php.
 */
final class VisitanteRutas extends VisitanteBase
{
    public array $datos = ['rutas' => []];
    /** @var list<list<string>> */
    private array $pila = [];

    protected function visitar(Node $node): void
    {
        if ($node instanceof Expr\MethodCall && $node->name instanceof Node\Identifier
            && $node->name->toString() === 'withRouting') {
            foreach ($node->getArgs() as $arg) {
                if ($arg->name !== null && ($archivo = $this->archivo($arg->value)) !== null) {
                    $this->datos['rutas'][] = [
                        'tipo' => 'registro', 'grupo' => $arg->name->toString(), 'archivo' => $archivo,
                        'linea' => $node->getStartLine(),
                    ];
                }
            }
            return;
        }
        $grupo = $this->leerGrupo($node);
        if ($grupo !== null) {
            $grupo['heredado'] = array_merge(...$this->pila ?: [[]]);
            $this->datos['rutas'][] = $grupo + ['linea' => $node->getStartLine()];
            $this->pila[] = $grupo['middleware'];
            $node->setAttribute('esGrupo', true);
        }
    }

    protected function salir(Node $node): void
    {
        if ($node->getAttribute('esGrupo')) {
            array_pop($this->pila);
        }
    }

    /** Grupo de rutas en forma de cadena de métodos o de Route::group([...]). */
    private function leerGrupo(Node $node): ?array
    {
        if (!($node instanceof Expr\MethodCall || $node instanceof Expr\StaticCall)
            || !$node->name instanceof Node\Identifier || $node->name->toString() !== 'group') {
            return null;
        }
        $grupo = ['tipo' => 'grupo', 'middleware' => [], 'prefijo' => null, 'archivo' => null];
        $args = $node->getArgs();
        if ($args && $args[0]->value instanceof Expr\Array_) {
            foreach ($args[0]->value->items as $item) {
                $clave = $item?->key instanceof Node\Scalar\String_ ? $item->key->value : null;
                if ($clave === 'middleware') {
                    $grupo['middleware'] = $this->lista($item->value);
                } elseif ($clave === 'prefix') {
                    $grupo['prefijo'] = self::textoLiteral($item->value);
                }
            }
            $args = array_slice($args, 1);
        }
        $grupo['archivo'] = $args ? $this->archivo($args[0]->value) : null;
        $eslabon = $node instanceof Expr\MethodCall ? $node->var : null;
        for (; $eslabon instanceof Expr\MethodCall || $eslabon instanceof Expr\StaticCall;
             $eslabon = $eslabon instanceof Expr\MethodCall ? $eslabon->var : null) {
            $metodo = $eslabon->name instanceof Node\Identifier ? $eslabon->name->toString() : '';
            if ($metodo === 'middleware') {
                $grupo['middleware'] = array_merge($grupo['middleware'], $this->middlewareDe($eslabon));
            } elseif ($metodo === 'prefix') {
                $grupo['prefijo'] = self::textoLiteral($eslabon->getArgs()[0] ?? null);
            }
        }
        return $grupo;
    }

    private function middlewareDe(Expr\MethodCall|Expr\StaticCall $llamada): array
    {
        if (!$llamada->name instanceof Node\Identifier || $llamada->name->toString() !== 'middleware') {
            return [];
        }
        return array_merge([], ...array_map(fn ($a) => $this->lista($a->value), $llamada->getArgs()));
    }

    /** Lista de middleware: cadenas, arreglos de cadenas y Clase::class. */
    private function lista(Node $expr): array
    {
        if ($expr instanceof Expr\Array_) {
            return array_merge(...array_map(fn ($i) => $i ? $this->lista($i->value) : [], $expr->items ?: [null]));
        }
        if ($expr instanceof Expr\ClassConstFetch && $expr->class instanceof Node\Name) {
            return [$expr->class->toString()];
        }
        // Caso de una enumeración: MiddlewareGroup::WEB->value (UNIT3D, versión 6)
        if ($expr instanceof Expr\PropertyFetch && $expr->var instanceof Expr\ClassConstFetch
            && $expr->var->class instanceof Node\Name && $expr->var->name instanceof Node\Identifier) {
            return [$expr->var->class->toString() . '::' . $expr->var->name->toString() . '->value'];
        }
        $texto = self::textoLiteral($expr);
        return $texto === null ? [] : [$texto];
    }

    /** Archivo de rutas: "routes/web.php" a partir de base_path(...) o __DIR__.'/../routes/web.php'. */
    private function archivo(Node $expr): ?string
    {
        $texto = null;
        if ($expr instanceof Expr\FuncCall && $expr->getArgs()) {
            $texto = self::textoLiteral($expr->getArgs()[0]);
        } elseif ($expr instanceof Expr\BinaryOp\Concat) {
            $texto = $expr->right instanceof Node\Scalar\String_ ? $expr->right->value : self::textoLiteral($expr);
        } elseif ($expr instanceof Node\Scalar\String_) {
            $texto = $expr->value;
        }
        if ($texto === null || !str_ends_with($texto, '.php')) {
            return null;
        }
        return ltrim(preg_replace('#^(/?\.\./)+|^/#', '', $texto), '/');
    }
}
