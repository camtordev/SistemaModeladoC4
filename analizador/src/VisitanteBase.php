<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;
use PhpParser\NodeVisitorAbstract;

/**
 * Lleva la clase y el método en que se encuentra cada nodo, porque la
 * evidencia de cada regla indica dónde ocurre un dato (Anexo C, Tabla C.2).
 */
abstract class VisitanteBase extends NodeVisitorAbstract
{
    protected ?string $clase = null;
    protected ?string $metodo = null;
    /** @var array<string, list<array<string, mixed>>> */
    public array $datos = [];

    public function enterNode(Node $node)
    {
        if ($node instanceof Node\Stmt\ClassLike && $node->name !== null) {
            $this->clase = isset($node->namespacedName) ? $node->namespacedName->toString() : $node->name->toString();
        } elseif ($node instanceof Node\Stmt\ClassMethod) {
            $this->metodo = $node->name->toString();
        }
        $this->visitar($node);
        return null;
    }

    public function leaveNode(Node $node)
    {
        if ($node instanceof Node\Stmt\ClassMethod) {
            $this->metodo = null;
        } elseif ($node instanceof Node\Stmt\ClassLike) {
            $this->clase = null;
        }
        $this->salir($node);
        return null;
    }

    abstract protected function visitar(Node $node): void;

    protected function salir(Node $node): void
    {
    }

    /** Texto literal de una expresión: una cadena o el primer literal de una concatenación. */
    public static function textoLiteral(?Node $expr): ?string
    {
        if ($expr instanceof Node\Arg) {
            $expr = $expr->value;
        }
        if ($expr instanceof Node\Scalar\String_) {
            return $expr->value;
        }
        if ($expr instanceof Node\Expr\BinaryOp\Concat) {
            return self::textoLiteral($expr->left) ?? self::textoLiteral($expr->right);
        }
        return null;
    }

    /** @return array{clase: ?string, metodo: ?string, linea: int} */
    protected function lugar(Node $node): array
    {
        return ['clase' => $this->clase, 'metodo' => $this->metodo, 'linea' => $node->getStartLine()];
    }
}
