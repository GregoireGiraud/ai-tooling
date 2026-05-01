<?php

declare(strict_types=1);

namespace App\EndOfLife;

use App\EndOfLife\Exception\EndOfLifeException;

interface EndOfLifeClientInterface
{
    /**
     * @return array<string, mixed>
     *
     * @throws EndOfLifeException
     */
    public function getProducts(): array;

    /**
     * @return array<string, mixed>
     *
     * @throws EndOfLifeException
     */
    public function getProduct(string $slug): array;

    /**
     * @return array<string, mixed>
     *
     * @throws EndOfLifeException
     */
    public function getLatestRelease(string $slug): array;
}
