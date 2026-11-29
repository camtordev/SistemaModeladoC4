<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;
use PhpParser\Node\Expr;

/**
 * Campo "cadenas" de la Tabla 31: direcciones web literales, con la
 * variable, propiedad o constante a la que se asignan y la llamada en que
 * se usan (R1-07, R1-19). También los textos con la palabra ssh (R1-15).
 * Las direcciones con variables, como "https://hub.docker.com/v2/repositories/$repo/tags",
 * se devuelven con cada variable entre llaves (R1-07, Coolify: Tabla C.9).
 */
final class VisitanteCadenas extends VisitanteBase
{
    public array $datos = ['cadenas' => []];

    protected function visitar(Node $node): void
    {
        $texto = match (true) {
            $node instanceof Node\Scalar\String_ => $node->value,
            $node instanceof Node\Scalar\InterpolatedString => $this->plantilla($node),
            default => null,
        };
        if ($texto === null || !(self::esUrl($texto) || preg_match('/\bssh\b/i', $texto))) {
            return;
        }
        if ($node->getAttribute('parent') instanceof Node\Scalar\InterpolatedString) {
            return;
        }
        $this->datos['cadenas'][] = ['valor' => $texto, 'variable' => $this->variableDestino($node),
            'llamada' => $this->llamadaQueLaUsa($node)] + $this->lugar($node);
    }

    public static function esUrl(string $texto): bool
    {
        return (bool) preg_match('#^https?://#i', $texto);
    }

    private function plantilla(Node\Scalar\InterpolatedString $node): string
    {
        $texto = '';
        foreach ($node->parts as $parte) {
            $texto .= $parte instanceof Node\InterpolatedStringPart ? $parte->value
                : '{$' . ($parte instanceof Expr\Variable && is_string($parte->name) ? $parte->name : 'x') . '}';
        }
        return $texto;
    }

    /** Nombre de la variable, propiedad, constante o clave de arreglo que recibe la cadena. */
    private function variableDestino(Node $node): ?string
    {
        $padre = $node->getAttribute('parent');
        while ($padre instanceof Expr\BinaryOp\Concat) {
            $padre = $padre->getAttribute('parent');
        }
        return match (true) {
            $padre instanceof Expr\Assign && $padre->var instanceof Expr\Variable
                && is_string($padre->var->name) => $padre->var->name,
            $padre instanceof Expr\Assign && $padre->var instanceof Expr\PropertyFetch
                && $padre->var->name instanceof Node\Identifier => $padre->var->name->toString(),
            $padre instanceof Node\PropertyItem, $padre instanceof Node\Const_ => $padre->name->toString(),
            $padre instanceof Node\ArrayItem && $padre->key instanceof Node\Scalar\String_ => $padre->key->value,
            $padre instanceof Node\Param && $padre->var instanceof Expr\Variable
                && is_string($padre->var->name) => $padre->var->name,
            default => null,
        };
    }

    /** Llamada de la que la cadena es argumento directo, por ejemplo "Http::get". */
    private function llamadaQueLaUsa(Node $node): ?string
    {
        $padre = $node->getAttribute('parent');
        while ($padre instanceof Expr\BinaryOp\Concat) {
            $padre = $padre->getAttribute('parent');
        }
        if (!$padre instanceof Node\Arg) {
            return null;
        }
        $llamada = $padre->getAttribute('parent');
        return match (true) {
            $llamada instanceof Expr\StaticCall && $llamada->class instanceof Node\Name
                && $llamada->name instanceof Node\Identifier
                => $llamada->class->toString() . '::' . $llamada->name->toString(),
            ($llamada instanceof Expr\MethodCall || $llamada instanceof Expr\NullsafeMethodCall)
                && $llamada->name instanceof Node\Identifier
                => '->' . $llamada->name->toString(),
            $llamada instanceof Expr\FuncCall && $llamada->name instanceof Node\Name => $llamada->name->toString(),
            $llamada instanceof Expr\New_ && $llamada->class instanceof Node\Name
                => 'new ' . $llamada->class->toString(),
            default => null,
        };
    }
}
