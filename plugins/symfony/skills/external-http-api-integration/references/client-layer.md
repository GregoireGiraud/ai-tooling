## Client Layer

The client is the transport boundary.

Rules:

- always code against an interface
- concrete client uses Symfony scoped `HttpClientInterface`
- client returns decoded `array<string, mixed>` or `array<mixed>` payloads
- client performs minimal logic: request, decode, transport error normalization
- client does not create DTOs or make business decisions

Interface:

```php
<?php

namespace App\ExampleApi;

use App\ExampleApi\Exception\ExampleApiException;

interface ExampleApiClientInterface
{
    /**
     * @return array<string, mixed>
     *
     * @throws ExampleApiException
     */
    public function getItems(): array;

    /**
     * @return array<string, mixed>
     *
     * @throws ExampleApiException
     */
    public function getItem(string $id): array;
}
```

Concrete client:

```php
<?php

namespace App\ExampleApi;

use App\ExampleApi\Exception\ExampleApiErrorCode;
use App\ExampleApi\Exception\ExampleApiException;
use Symfony\Component\DependencyInjection\Attribute\AsAlias;
use Symfony\Contracts\HttpClient\HttpClientInterface;

#[AsAlias(ExampleApiClientInterface::class, when: ['dev', 'prod'])]
final readonly class ExampleApiClient implements ExampleApiClientInterface
{
    public function __construct(private HttpClientInterface $exampleApiClient)
    {
    }

    public function getItems(): array
    {
        $response = $this->exampleApiClient->request('GET', '/items');

        return $response->toArray();
    }

    public function getItem(string $id): array
    {
        try {
            $response = $this->exampleApiClient->request('GET', sprintf('/items/%s', $id));

            return $response->toArray();
        } catch (\Throwable $exception) {
            throw new ExampleApiException(
                ExampleApiErrorCode::NETWORK_ERROR,
                previous: $exception,
                detail: $exception->getMessage(),
            );
        }
    }
}
```

Test stub:

```php
<?php

namespace App\ExampleApi;

use App\ExampleApi\Exception\ExampleApiErrorCode;
use App\ExampleApi\Exception\ExampleApiException;
use Symfony\Component\DependencyInjection\Attribute\AsAlias;

#[AsAlias(ExampleApiClientInterface::class, when: ['test'])]
final readonly class ExampleApiClientStub implements ExampleApiClientInterface
{
    private const array ITEMS = [
        '1' => ['id' => '1', 'status' => 'ready'],
        '2' => ['id' => '2', 'status' => 'pending'],
    ];

    public function getItems(): array
    {
        return ['items' => array_values(self::ITEMS)];
    }

    public function getItem(string $id): array
    {
        return ['item' => self::ITEMS[$id] ?? throw new ExampleApiException(ExampleApiErrorCode::NOT_FOUND)];
    }
}
```

Concrete public API example:

- See [endoflife.date skeleton](../assets/endoflife-skeleton/README.md) for a real Symfony scoped-client integration with concrete client, stub, and DTO implementations.
