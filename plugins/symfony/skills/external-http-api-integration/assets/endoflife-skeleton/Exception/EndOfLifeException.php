<?php

declare(strict_types=1);

namespace App\EndOfLife\Exception;

final class EndOfLifeException extends \RuntimeException
{
    public function __construct(
        public readonly EndOfLifeErrorCode $errorCode,
        public readonly ?string $detail = null,
        int $code = 0,
        ?\Throwable $previous = null,
    ) {
        parent::__construct(
            $detail ? sprintf('%s (%s)', $errorCode->value, $detail) : $errorCode->value,
            $code,
            $previous,
        );
    }
}
