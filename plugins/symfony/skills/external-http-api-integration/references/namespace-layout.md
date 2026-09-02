## Namespace Layout

Keep the whole integration under one namespace named after the external system.

```text
src/ExampleApi/
├── DTO/
│   ├── ExampleItem.php
│   └── ExampleItemCollection.php
├── Enum/
│   └── ExampleStatus.php
├── Exception/
│   ├── ExampleApiErrorCode.php
│   └── ExampleApiException.php
├── ExampleApiClient.php
├── ExampleApiClientInterface.php
├── ExampleApiClientStub.php
└── ExampleApiRepository.php
```

Boundary rules:

- External callers use the repository only.
- DTOs, enums, and exceptions belong to the integration namespace.
- Client implementations are transport details and should be treated as internal.
- Do not mix unrelated domain services or entities into this namespace.

Suggested creation order:

1. Repository public methods
2. DTOs and enums
3. Client interface
4. Concrete client
5. Stub client
6. Exception and error code

Anti-patterns:

- `src/Service/SomeApiService.php` plus DTOs scattered elsewhere
- Controllers or managers injecting the client directly
- Returning vendor arrays outside the namespace
