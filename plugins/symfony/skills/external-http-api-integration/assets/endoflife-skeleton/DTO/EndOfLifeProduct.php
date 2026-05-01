<?php

declare(strict_types=1);

namespace App\EndOfLife\DTO;

use App\EndOfLife\Enum\EndOfLifeCategory;
use App\EndOfLife\Exception\EndOfLifeErrorCode;
use App\EndOfLife\Exception\EndOfLifeException;

final readonly class EndOfLifeProduct
{
    /**
     * @param list<string> $aliases
     * @param list<string> $tags
     */
    public function __construct(
        public string $name,
        public string $label,
        public EndOfLifeCategory $category,
        public array $aliases,
        public array $tags,
        public ?string $htmlUrl,
        public ?string $releasePolicyUrl,
    ) {
    }

    /** @param array<string, mixed> $payload */
    public static function fromApi(array $payload): self
    {
        $links = $payload['links'] ?? [];
        if (!is_array($links)) {
            throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Links payload must be an array');
        }

        $aliases = $payload['aliases'] ?? [];
        $tags = $payload['tags'] ?? [];

        if (!is_array($aliases) || !is_array($tags)) {
            throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Aliases and tags must be arrays');
        }

        return new self(
            name: (string) ($payload['name'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing product name')),
            label: (string) ($payload['label'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing product label')),
            category: EndOfLifeCategory::from($payload['category'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing category')),
            aliases: array_values(array_map(strval(...), $aliases)),
            tags: array_values(array_map(strval(...), $tags)),
            htmlUrl: isset($links['html']) ? (string) $links['html'] : null,
            releasePolicyUrl: isset($links['releasePolicy']) ? (string) $links['releasePolicy'] : null,
        );
    }
}
