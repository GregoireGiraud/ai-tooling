<?php

declare(strict_types=1);

namespace App\EndOfLife;

use App\EndOfLife\Exception\EndOfLifeErrorCode;
use App\EndOfLife\Exception\EndOfLifeException;
use Symfony\Component\DependencyInjection\Attribute\AsAlias;

#[AsAlias(EndOfLifeClientInterface::class, when: ['test'])]
final readonly class EndOfLifeClientStub implements EndOfLifeClientInterface
{
    private const array PRODUCTS = [
        [
            'name' => 'symfony',
            'aliases' => [],
            'label' => 'Symfony',
            'category' => 'framework',
            'tags' => ['framework', 'php-runtime'],
            'uri' => 'https://endoflife.date/api/v1/products/symfony',
        ],
        [
            'name' => 'api-platform',
            'aliases' => [],
            'label' => 'API Platform',
            'category' => 'framework',
            'tags' => ['framework', 'php-runtime'],
            'uri' => 'https://endoflife.date/api/v1/products/api-platform',
        ],
        [
            'name' => 'postgresql',
            'aliases' => ['postgres', 'pg', 'psql', 'pgsql'],
            'label' => 'PostgreSQL',
            'category' => 'database',
            'tags' => ['database'],
            'uri' => 'https://endoflife.date/api/v1/products/postgresql',
        ],
    ];

    private const array PRODUCT_DETAILS = [
        'symfony' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => 'symfony',
                'aliases' => [],
                'label' => 'Symfony',
                'category' => 'framework',
                'tags' => ['framework', 'php-runtime'],
                'versionCommand' => 'composer show | grep "symfony/"',
                'identifiers' => [],
                'labels' => [
                    'eoas' => 'Active Support',
                    'discontinued' => null,
                    'eol' => 'Security Support',
                    'eoes' => null,
                ],
                'links' => [
                    'icon' => 'https://cdn.jsdelivr.net/npm/simple-icons/icons/symfony.svg',
                    'html' => 'https://endoflife.date/symfony',
                    'releasePolicy' => 'https://symfony.com/releases',
                ],
                'releases' => [],
            ],
        ],
        'api-platform' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => 'api-platform',
                'aliases' => [],
                'label' => 'API Platform',
                'category' => 'framework',
                'tags' => ['framework', 'php-runtime'],
                'versionCommand' => 'composer show api-platform/core | grep versions',
                'identifiers' => [],
                'labels' => [
                    'eoas' => 'Active Support',
                    'discontinued' => null,
                    'eol' => 'Security Support',
                    'eoes' => null,
                ],
                'links' => [
                    'icon' => null,
                    'html' => 'https://endoflife.date/api-platform',
                    'releasePolicy' => 'https://api-platform.com/docs/extra/releases/',
                ],
                'releases' => [],
            ],
        ],
        'postgresql' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => 'postgresql',
                'aliases' => ['postgres', 'pg', 'psql', 'pgsql'],
                'label' => 'PostgreSQL',
                'category' => 'database',
                'tags' => ['database'],
                'versionCommand' => 'psql -c "SELECT version();"',
                'identifiers' => [],
                'labels' => [
                    'eoas' => null,
                    'discontinued' => null,
                    'eol' => 'Support Status',
                    'eoes' => null,
                ],
                'links' => [
                    'icon' => 'https://cdn.jsdelivr.net/npm/simple-icons/icons/postgresql.svg',
                    'html' => 'https://endoflife.date/postgresql',
                    'releasePolicy' => 'https://www.postgresql.org/support/versioning/',
                ],
                'releases' => [],
            ],
        ],
    ];

    private const array LATEST_RELEASES = [
        'symfony' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => '8.0',
                'codename' => null,
                'label' => '8.0',
                'releaseDate' => '2025-11-27',
                'isLts' => false,
                'ltsFrom' => null,
                'isEoas' => false,
                'eoasFrom' => '2026-07-31',
                'isEol' => false,
                'eolFrom' => '2026-07-31',
                'isMaintained' => true,
                'latest' => [
                    'name' => '8.0.8',
                    'date' => '2026-03-31',
                    'link' => 'https://symfony.com/blog/symfony-8-0-8-released',
                ],
                'custom' => null,
            ],
        ],
        'api-platform' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => '4.3',
                'codename' => null,
                'label' => '4.3',
                'releaseDate' => '2026-03-13',
                'isLts' => false,
                'ltsFrom' => null,
                'isEoas' => false,
                'eoasFrom' => null,
                'isEol' => false,
                'eolFrom' => null,
                'isMaintained' => true,
                'latest' => [
                    'name' => '4.3.4',
                    'date' => '2026-04-30',
                    'link' => 'https://github.com/api-platform/core/releases/tag/v4.3.4',
                ],
                'custom' => null,
            ],
        ],
        'postgresql' => [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => [
                'name' => '18',
                'codename' => null,
                'label' => '18',
                'releaseDate' => '2025-09-25',
                'isLts' => false,
                'ltsFrom' => null,
                'isEoas' => false,
                'eoasFrom' => null,
                'isEol' => false,
                'eolFrom' => '2030-11-14',
                'isMaintained' => true,
                'latest' => [
                    'name' => '18.3',
                    'date' => '2026-02-23',
                    'link' => 'https://www.postgresql.org/docs/release/18.3/',
                ],
                'custom' => null,
            ],
        ],
    ];

    public function getProducts(): array
    {
        return [
            'schema_version' => '1.2.1',
            'generated_at' => '2026-05-01T05:18:23+00:00',
            'result' => self::PRODUCTS,
        ];
    }

    public function getProduct(string $slug): array
    {
        return self::PRODUCT_DETAILS[$slug] ?? throw new EndOfLifeException(EndOfLifeErrorCode::UNKNOWN_PRODUCT, detail: $slug);
    }

    public function getLatestRelease(string $slug): array
    {
        return self::LATEST_RELEASES[$slug] ?? throw new EndOfLifeException(EndOfLifeErrorCode::UNKNOWN_PRODUCT, detail: $slug);
    }
}