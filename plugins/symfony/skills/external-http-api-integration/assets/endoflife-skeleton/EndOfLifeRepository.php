<?php

declare(strict_types=1);

namespace App\EndOfLife;

use App\EndOfLife\DTO\EndOfLifeLatestRelease;
use App\EndOfLife\DTO\EndOfLifeProduct;
use App\EndOfLife\DTO\EndOfLifeProductSummary;
use App\EndOfLife\Exception\EndOfLifeErrorCode;
use App\EndOfLife\Exception\EndOfLifeException;

final readonly class EndOfLifeRepository
{
    public function __construct(private EndOfLifeClientInterface $client)
    {
    }

    /**
     * @return list<EndOfLifeProductSummary>
     */
    public function getProducts(): array
    {
        $payload = $this->client->getProducts();
        $result = $payload['result'] ?? throw new EndOfLifeException(
            EndOfLifeErrorCode::INVALID_RESPONSE,
            detail: 'Missing result payload for product list',
        );

        if (!is_array($result)) {
            throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Product list must be an array');
        }

        return array_map(static fn (mixed $item): EndOfLifeProductSummary => EndOfLifeProductSummary::fromApi(
            is_array($item) ? $item : throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Product list item must be an array')
        ), array_values($result));
    }

    public function getProduct(string $slug): EndOfLifeProduct
    {
        $payload = $this->client->getProduct($slug);
        $result = $payload['result'] ?? throw new EndOfLifeException(
            EndOfLifeErrorCode::INVALID_RESPONSE,
            detail: 'Missing result payload for product details',
        );

        return EndOfLifeProduct::fromApi($result);
    }

    public function getLatestRelease(string $slug): EndOfLifeLatestRelease
    {
        $payload = $this->client->getLatestRelease($slug);
        $result = $payload['result'] ?? throw new EndOfLifeException(
            EndOfLifeErrorCode::INVALID_RESPONSE,
            detail: 'Missing result payload for latest release',
        );

        return EndOfLifeLatestRelease::fromApi($result);
    }
}
