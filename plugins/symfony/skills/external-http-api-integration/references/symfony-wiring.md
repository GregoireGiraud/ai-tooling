## Symfony Wiring

Use a dedicated scoped client for each integration.

Example HTTP client configuration:

```yaml
framework:
  http_client:
    scoped_clients:
      exampleApi.client:
        base_uri: "%env(EXAMPLE_API_BASE_URI)%"
        timeout: 10
        headers:
          Accept: "application/json"
```

Constructor injection pattern:

```php
public function __construct(private HttpClientInterface $exampleApiClient)
{
}
```

Service binding pattern:

- concrete client is aliased to the interface in `dev` and `prod`
- stub client is aliased to the same interface in `test`
- the repository depends only on the interface

Why scoped clients matter:

- base URI, headers, and timeouts stay integration-specific
- one integration cannot accidentally mutate another integration's HTTP behavior
- the namespace stays explicit about which external system it calls

Avoid:

- injecting the generic `http_client` into multiple unrelated integrations
- sharing one broad API service across several vendors
- storing vendor-specific configuration outside the integration boundary without a clear reason
