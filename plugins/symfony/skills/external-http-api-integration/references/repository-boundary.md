## Repository Boundary

The repository is the public facade of the integration.

Responsibilities:

- expose typed methods to the rest of the app
- call the client interface
- validate required payload fragments
- convert raw payloads into DTOs, collections, and enums
- surface integration-specific exceptions when mapping fails

Non-responsibilities:

- building HTTP requests
- holding scoped client configuration
- returning raw decoded arrays
- leaking vendor field names into callers

Example skeleton:

```php
<?php

namespace App\ExampleApi;

use App\ExampleApi\DTO\ExampleItem;
use App\ExampleApi\Exception\ExampleApiErrorCode;
use App\ExampleApi\Exception\ExampleApiException;

final readonly class ExampleApiRepository
{
    public function __construct(private ExampleApiClientInterface $client)
    {
    }

    public function getItem(string $id): ExampleItem
    {
        $payload = $this->client->getItem($id);
        $item = $payload['item'] ?? throw new ExampleApiException(
            ExampleApiErrorCode::INVALID_RESPONSE,
            detail: 'Missing item payload'
        );

        return ExampleItem::fromApi($item);
    }
}
```

Review question:

- If the client disappeared and only the repository remained, would outside callers still have everything they need?
