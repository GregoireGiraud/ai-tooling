## End-of-life Skeleton

This asset folder is a small reusable scaffold for a Symfony external HTTP integration based on the public `endoflife.date` API.

Included files:

- `EndOfLifeRepository.php`
- `EndOfLifeClientInterface.php`
- `EndOfLifeClient.php`
- `EndOfLifeClientStub.php`
- `DTO/EndOfLifeProductSummary.php`
- `DTO/EndOfLifeProduct.php`
- `DTO/EndOfLifeLatestRelease.php`
- `Enum/EndOfLifeCategory.php`
- `Exception/EndOfLifeErrorCode.php`
- `Exception/EndOfLifeException.php`
- `http_client.yaml`

How to use it:

1. Copy the files into `src/EndOfLife` in the target project.
2. Adjust namespaces if your application root namespace differs.
3. Register the scoped client config from `http_client.yaml`.
4. Expand DTOs only after confirming which fields your application actually needs.
5. Keep the client thin and move all response validation into the repository and DTO constructors.

What is intentionally omitted:

- no collection DTO for release cycles
- no identifier DTOs
- no persistence or domain glue
- no logging or caching policy

The scaffold is meant to demonstrate the boundary and wiring pattern, not to be a complete SDK.
