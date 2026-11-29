<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;
use PhpParser\Node\Expr;

/**
 * Campo "llamadas" de la Tabla 31: funciones, métodos estáticos, métodos de
 * objetos y creación de objetos, con el nombre resuelto, la línea y el
 * primer argumento literal (R1-07, R1-10, R1-15, R1-17, R2-07).
 */
final class VisitanteLlamadas extends VisitanteBase
{
    public array $datos = ['llamadas' => []];

    protected function visitar(Node $node): void
    {
        $nombre = $this->nombreLlamada($node);
        if ($nombre === null) {
            return;
        }
        $args = $node instanceof Expr\CallLike && !$node->isFirstClassCallable() ? $node->getArgs() : [];
        $this->datos['llamadas'][] = ['nombre' => $nombre, 'argumento' => self::textoLiteral($args[0] ?? null)]
            + $this->lugar($node);
    }

    /** Nombre de la llamada: "ldap_connect", "Clase::metodo", "$var->metodo", "new Clase". */
    private function nombreLlamada(Node $node): ?string
    {
        if ($node instanceof Expr\FuncCall && $node->name instanceof Node\Name) {
            return $node->name->toString();
        }
        if ($node instanceof Expr\StaticCall && $node->class instanceof Node\Name
            && $node->name instanceof Node\Identifier) {
            return $node->class->toString() . '::' . $node->name->toString();
        }
        if (($node instanceof Expr\MethodCall || $node instanceof Expr\NullsafeMethodCall)
            && $node->name instanceof Node\Identifier) {
            $objeto = match (true) {
                $node->var instanceof Expr\Variable && is_string($node->var->name) => '$' . $node->var->name,
                $node->var instanceof Expr\PropertyFetch && $node->var->name instanceof Node\Identifier
                    => '->' . $node->var->name->toString(),
                default => '',
            };
            return $objeto . '->' . $node->name->toString();
        }
        if ($node instanceof Expr\New_ && $node->class instanceof Node\Name) {
            return 'new ' . $node->class->toString();
        }
        return null;
    }
}
