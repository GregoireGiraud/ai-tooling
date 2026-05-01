<?php

declare(strict_types=1);

namespace App\EndOfLife\DTO;

use App\EndOfLife\Exception\EndOfLifeErrorCode;
use App\EndOfLife\Exception\EndOfLifeException;

final readonly class EndOfLifeLatestRelease
{
    public function __construct(
        public string $name,
        public string $label,
        public bool $isLts,
        public bool $isMaintained,
        public ?string $eolFrom,
        public string $latestVersion,
        public ?string $latestDate,
        public ?string $latestLink,
    ) {
    }

    /** @param array<string, mixed> $payload */
    public static function fromApi(array $payload): self
    {
        $latest = $payload['latest'] ?? throw new EndOfLifeException(
            EndOfLifeErrorCode::INVALID_RESPONSE,
            detail: 'Missing latest payload',
        );

        if (!is_array($latest)) {
            throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Latest payload must be an array');
        }

        return new self(
            name: (string) ($payload['name'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing cycle name')),
            label: (string) ($payload['label'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing cycle label')),
            isLts: (bool) ($payload['isLts'] ?? false),
            isMaintained: (bool) ($payload['isMaintained'] ?? false),
            eolFrom: isset($payload['eolFrom']) ? (string) $payload['eolFrom'] : null,
            latestVersion: (string) ($latest['name'] ?? throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Missing latest version')),
            latestDate: isset($latest['date']) ? (string) $latest['date'] : null,
            latestLink: isset($latest['link']) ? (string) $latest['link'] : null,
        );
    }
}
