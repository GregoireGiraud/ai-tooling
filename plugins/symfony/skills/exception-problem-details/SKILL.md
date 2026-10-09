---
name: exception-problem-details
description: "Audit or refactor Symfony application exceptions and HTTP API errors with catchable module families, stable error codes, safe context, translation, and RFC 9457 Problem Details. Use when changing exception hierarchies, error codes, exception-to-HTTP conversion, or API error contracts."
---

# Exception and Problem Details contracts

Keep application failures understandable at their source and render them for each caller at the boundary. RFC 9457 defines an HTTP API response format, not a base class for every PHP exception.

## Inspect the existing contracts

Before changing an exception family, find its throw and catch sites, its callers in commands and HTML controllers, the active API Platform and Symfony error handlers, and the response shapes consumed by tests or clients. Check authentication, protocol-specific endpoints, redirects, and response headers before installing a broad exception listener.

## Model application errors

- Use a module exception family when callers need one type to catch failures from that module. Keep a shared application root if the project already uses one, and review every catch of that root before extending its hierarchy. Add a narrower subclass only when callers need distinct recovery behavior.
- Give anticipated application failures a stable, typed error code. A single backed enum is a reasonable starting catalog; scope its string values by domain, such as `calendar/unavailable`. An enum may derive a default English title from its cases. Do not maintain a second title enum or infer identity by parsing messages.
- PHP enums cannot inherit from each other. If the catalog needs to split later, separate domain enums can implement a small shared interface. Preserve published code values and problem type URIs during that split.
- Carry the code, useful structured context, and `previous` from the point where the failure is known. Keep occurrence-specific detail optional. Prefer typed properties or value objects when a caller's behavior depends on context; do not make callers parse `getMessage()` or a vendor payload.
- Keep the exception message readable in English for dumps and diagnostics. Translate user-facing titles and safe details when rendering, with the caller's locale. A thrown exception has no automatic translation context.
- Normalize known vendor, transport, and mapping failures at a module boundary when its callers need the module exception contract; preserve the original cause. Leave programming defects and unrelated PHP errors as their original types.

## Render HTTP API problems

- Apply RFC 9457 only where the response is an HTTP API error and the endpoint's protocol permits it. Preserve existing OAuth, JSON-RPC, security, and HTML error contracts unless that protocol is intentionally migrated.
- For each **public** error code, derive one stable `type` URI from its domain-scoped value, such as `/errors/calendar/unavailable`. Prefer an absolute URI under a controlled origin when publishing an API. `type` identifies the problem category; `instance`, when present, identifies an occurrence. Do not publish every internal code automatically.
- Document each public type's URI, short title, recommended HTTP status, meaning, and client action. An HTTP URI should resolve to human-readable documentation when practical. A type normally has one recommended status; split types when clients need different status semantics.
- Resolve the actual status, translated title, safe detail, and explicitly approved extension members at the HTTP boundary from the code and structured context. If a `status` member is present, it must equal the HTTP response status. Return `application/problem+json` for JSON Problem Details. Keep the `code` extension only when an existing client contract or a distinct consumer need justifies it; clients should identify RFC 9457 problems by `type`.
- Never serialize `previous`, stack traces, local paths, vendor bodies, or arbitrary diagnostic context as extensions. Render unexpected server errors as a generic problem and retain their diagnostics in logs.
- Use the installed API Platform error facilities for API Platform operations where they fit. For custom JSON routes, use a scoped conversion path. Preserve validation extensions, frontend-consumed fields, authentication headers, redirects, and content negotiation during migration.

## Verify

Test a module catch with its code, context, and original cause; a public problem's `type`, status, title, content type, safe detail, and allowed extensions; and a generic unexpected failure that does not reveal diagnostics. Test translation at rendering and the existing HTML, OAuth, JSON-RPC, validation, and client-specific error paths touched by the change. Compare actual responses with the prior contracts before removing compatibility fields.

Consult [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html), the [PHP enum rules](https://www.php.net/manual/en/language.enumerations.object-differences.php), and the installed [API Platform error handling](https://api-platform.com/docs/core/errors/) when a design depends on their precise behavior.
