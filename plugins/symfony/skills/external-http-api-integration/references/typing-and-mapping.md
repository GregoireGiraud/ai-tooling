## Typing and Mapping

The repository and DTO layer absorb vendor payload shape.

Use DTOs for structured responses:

```php
<?php

namespace App\ExampleApi\DTO;

use App\ExampleApi\Enum\ExampleStatus;
use App\ExampleApi\Exception\ExampleApiErrorCode;
use App\ExampleApi\Exception\ExampleApiException;

final readonly class ExampleItem
{
    public function __construct(
        public string $id,
        public ExampleStatus $status,
        public ?string $label,
    ) {
    }

    /** @param array<string, mixed> $payload */
    public static function fromApi(array $payload): self
    {
        return new self(
            id: $payload['id'] ?? throw new ExampleApiException(ExampleApiErrorCode::INVALID_RESPONSE, detail: 'Missing id'),
            status: ExampleStatus::from($payload['status'] ?? throw new ExampleApiException(ExampleApiErrorCode::INVALID_RESPONSE, detail: 'Missing status')),
            label: $payload['label'] ?? null,
        );
    }
}
```

Use enums for stable external value sets:

```php
<?php

namespace App\ExampleApi\Enum;

enum ExampleStatus: string
{
    case Ready = 'ready';
    case Pending = 'pending';
    case Failed = 'failed';
}
```

Use one integration exception plus an optional error-code enum:

```php
<?php

namespace App\ExampleApi\Exception;

enum ExampleApiErrorCode: string
{
    case NETWORK_ERROR = 'network_error';
    case INVALID_RESPONSE = 'invalid_response';
    case NOT_FOUND = 'not_found';
}

final class ExampleApiException extends \RuntimeException
{
    public function __construct(
        public readonly ExampleApiErrorCode $errorCode,
        public readonly ?string $detail = null,
        int $code = 0,
        ?\Throwable $previous = null,
    ) {
        parent::__construct($detail ? sprintf('%s (%s)', $errorCode->value, $detail) : $errorCode->value, $code, $previous);
    }
}
```

Guidelines:

- prefer readonly DTOs
- prefer explicit required-field failures over silent nulls
- keep vendor key names inside `fromApi()` methods
- map arrays to DTO collections before returning them from the repository
