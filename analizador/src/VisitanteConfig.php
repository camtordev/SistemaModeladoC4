<?php

declare(strict_types=1);

namespace Analizador;

use PhpParser\Node;
use PhpParser\Node\Expr;

/**
 * Campos "config", "env" y "arreglo" (Tabla 31; Anexo C, Tabla C.2).
 * - config: claves leídas con config(), Config::get o $config->get (R1-06, R1-07).
 * - env: en config/*.php, la clave de env() y su valor por defecto (R0).
 * - arreglo: en config/*.php, el arreglo que devuelve el archivo, con sus
 *   valores literales y llamadas a env(): nombres de config/services.php
 *   (R1-06), URL por defecto de una clave (R1-07), discos (R1-18) y
 *   proveedores de IA (R1-20).
 */
final class VisitanteConfig extends VisitanteBase
{
    public array $datos = ['config' => [], 'env' => [], 'arreglo' => null];

    public function __construct(private readonly bool $esConfig)
    {
    }

    protected function visitar(Node $node): void
    {
        $clave = $this->claveLeida($node);
        if ($clave !== null) {
            $this->datos['config'][] = ['clave' => $clave] + $this->lugar($node);
        }
        if ($this->esConfig && $node instanceof Expr\FuncCall && $node->name instanceof Node\Name
            && $node->name->toLowerString() === 'env'
            && ($clave = self::textoLiteral($node->getArgs()[0] ?? null)) !== null) {
            $this->datos['env'][] = ['clave' => $clave, 'defecto' => $this->valor($node->getArgs()[1]->value ?? null),
                'linea' => $node->getStartLine()];
        }
        if ($this->esConfig && $node instanceof Node\Stmt\Return_ && $this->clase === null
            && $node->expr instanceof Expr\Array_) {
            $this->datos['arreglo'] = $this->valor($node->expr);
        }
    }

    /** Clave de configuración leída en una llamada, o null. */
    private function claveLeida(Node $node): ?string
    {
        if ($node instanceof Expr\FuncCall && $node->name instanceof Node\Name
            && $node->name->toLowerString() === 'config') {
            return self::textoLiteral($node->getArgs()[0] ?? null);
        }
        if ($node instanceof Expr\StaticCall && $node->class instanceof Node\Name
            && $node->name instanceof Node\Identifier
            && $node->class->toString() === 'Illuminate\Support\Facades\Config' && $node->name->toString() === 'get') {
            return self::textoLiteral($node->getArgs()[0] ?? null);
        }
        if ($node instanceof Expr\MethodCall && $node->name instanceof Node\Identifier
            && $node->name->toString() === 'get') {
            $objeto = $node->var;
            $nombre = match (true) {
                $objeto instanceof Expr\Variable && is_string($objeto->name) => $objeto->name,
                $objeto instanceof Expr\PropertyFetch && $objeto->name instanceof Node\Identifier
                    => $objeto->name->toString(),
                $objeto instanceof Expr\FuncCall && $objeto->name instanceof Node\Name => $objeto->name->toString(),
                default => '',
            };
            if (strtolower($nombre) === 'config') {
                return self::textoLiteral($node->getArgs()[0] ?? null);
            }
        }
        return null;
    }

    /** Valor literal de una expresión del archivo de configuración. */
    private function valor(?Node $expr): mixed
    {
        return match (true) {
            $expr === null => null,
            $expr instanceof Node\Scalar\String_,
            $expr instanceof Node\Scalar\Int_,
            $expr instanceof Node\Scalar\Float_ => $expr->value,
            $expr instanceof Expr\ConstFetch => match ($expr->name->toLowerString()) {
                'true' => true, 'false' => false, default => null,
            },
            $expr instanceof Expr\FuncCall && $expr->name instanceof Node\Name
                && $expr->name->toLowerString() === 'env' => [
                'env' => self::textoLiteral($expr->getArgs()[0] ?? null),
                'defecto' => $this->valor($expr->getArgs()[1]->value ?? null),
            ],
            $expr instanceof Expr\Array_ => $this->arreglo($expr),
            $expr instanceof Expr\BinaryOp\Concat => $this->concatenar($expr),
            default => null,
        };
    }

    /** Une las partes de una concatenación; de env() se toma su valor por defecto. */
    private function concatenar(Expr\BinaryOp\Concat $expr): ?string
    {
        $partes = [];
        foreach ([$expr->left, $expr->right] as $lado) {
            $valor = $this->valor($lado);
            while (is_array($valor) && array_key_exists('env', $valor)) {
                $valor = $valor['defecto'];
            }
            $partes[] = is_scalar($valor) ? (string) $valor : '';
        }
        $texto = implode('', $partes);
        return $texto === '' ? null : $texto;
    }

    private function arreglo(Expr\Array_ $expr): array
    {
        $resultado = [];
        foreach ($expr->items as $item) {
            if ($item === null) {
                continue;
            }
            $esClave = $item->key instanceof Node\Scalar\String_ || $item->key instanceof Node\Scalar\Int_;
            $clave = $esClave ? $item->key->value : null;
            if ($clave === null) {
                $resultado[] = $this->valor($item->value);
            } else {
                $resultado[$clave] = $this->valor($item->value);
            }
        }
        return $resultado;
    }
}
