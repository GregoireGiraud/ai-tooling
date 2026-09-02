## Concrete Example: endoflife.date

A public API that demonstrates the pattern well: documented, easy to test, realistic scope.

**Assets:**

- [End-of-life skeleton PHP files](../assets/endoflife-skeleton/)

**API Documentation:**

- [Main API docs](https://endoflife.date/docs/api/v1/)
- [OpenAPI spec](https://endoflife.date/docs/api/v1/openapi.yml)

**Key API characteristics:**

- `/api/v1` versioned endpoints
- `301` redirects for product renames
- evolves with new response fields and enum values
- `404` returns HTML, not JSON
- includes `Retry-After` on rate limits

See the [scaffold README](../assets/endoflife-skeleton/README.md) for concrete implementation details.
