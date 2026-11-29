<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;

/**
 * Campo "clases" de la Tabla 31: nombre, tipo, herencia, interfaces y
 * métodos (R1-09, R1-13, R1-19, R2-04), y los casos de las enumeraciones. Campo "nombres": clases que el
 * archivo usa, ya resueltas (R1-07: Http o GuzzleHttp\Client; R1-15: Process).
 */
final class VisitanteClases extends VisitanteBase
{
    private const TIPOS = [
        Node\Stmt\Class_::class => 'clase',
        Node\Stmt\Interface_::class => 'interfaz',
        Node\Stmt\Trait_::class => 'trait',
        Node\Stmt\Enum_::class => 'enumeracion',
    ];

    public array $datos = ['clases' => [], 'nombres' => []];

    protected function visitar(Node $node): void
    {
        $padre = $node->getAttribute('parent');
        $esFuncionOConstante = $padre instanceof Node\Expr\FuncCall || $padre instanceof Node\Expr\ConstFetch;
        if ($node instanceof Node\Name\FullyQualified && !$esFuncionOConstante) {
            $this->datos['nombres'][$node->toString()] = true;
            return;
        }
        if (!$node instanceof Node\Stmt\ClassLike || $node->name === null) {
            return;
        }
        $hereda = $node instanceof Node\Stmt\Class_ && $node->extends ? $node->extends->toString() : null;
        $interfaces = $node instanceof Node\Stmt\Class_ ? $node->implements
            : ($node instanceof Node\Stmt\Interface_ ? $node->extends : []);
        $this->datos['clases'][] = [
            'nombre' => $this->clase,
            'tipo' => self::TIPOS[$node::class] ?? 'clase',
            'hereda' => $hereda,
            'implementa' => array_map(fn ($n) => $n->toString(), $interfaces),
            'metodos' => array_map(fn ($m) => $m->name->toString(), $node->getMethods()),
            'casos' => $node instanceof Node\Stmt\Enum_ ? $this->casos($node) : [],
            'linea' => $node->getStartLine(),
        ];
    }

    /** Valor de cada caso de una enumeración con valores, para resolver el middleware (R1-02, versión 6). */
    private function casos(Node\Stmt\Enum_ $enum): array
    {
        $casos = [];
        foreach ($enum->stmts as $stmt) {
            if ($stmt instanceof Node\Stmt\EnumCase && $stmt->expr instanceof Node\Scalar\String_) {
                $casos[$stmt->name->toString()] = $stmt->expr->value;
            }
        }
        return $casos;
    }
}
