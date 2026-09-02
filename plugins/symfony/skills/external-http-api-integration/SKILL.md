---
name: external-http-api-integration
description: "Build or refactor isolated Symfony external HTTP API namespaces with a repository entry point, interface-based client, scoped HttpClient, typed DTO mapping, enums, and integration-specific exceptions. Use when: creating a new API integration, cleaning up leaky HTTP code, adding endpoints, or standardizing an existing Symfony client wrapper."
argument-hint: "Integration name, API purpose, and whether this is a new namespace or a refactor"
---

# External HTTP API Integration

Build or maintain a self-contained Symfony namespace for an external HTTP API.

The target architecture is strict:

- all integration code lives under `src/IntegrationName`
- only the repository is meant to be called from outside the namespace
- the client talks to the outside world and returns raw decoded payloads only
- the repository converts those payloads into typed DTOs and enums

## When to Use

- Creating a new external HTTP API integration in Symfony
- Refactoring scattered HTTP calls into a dedicated namespace
- Adding endpoints to an existing integration that already follows this pattern
- Replacing raw arrays crossing application boundaries with DTOs
- Reviewing whether an existing integration leaks transport or vendor payload details

## Expected Outcome

- A dedicated namespace under `src/IntegrationName`
- A public repository that exposes the integration to the rest of the application
- A `ClientInterface`, concrete client, and test stub behind the same interface
- Raw HTTP payload handling isolated in the client layer
- Typed DTOs, enums, and exceptions isolated in the integration namespace
- No external caller depending on vendor payload shape, endpoint paths, or transport concerns

## Procedure

### 1. Set the Boundary First

- Put every class for the integration under `src/IntegrationName`
- Name the namespace after the external system, not after a business use case
- Decide early what the repository should expose to callers
- Treat everything except the repository as internal implementation detail

Use [namespace layout](references/namespace-layout.md) before creating files.

### 2. Define the Repository Contract

- Start from caller needs, not directly from endpoint names
- Repository methods must take typed inputs and return typed outputs
- Repository methods must never return `array<mixed>`
- Repository owns response validation and mapping failures

Use [repository boundary](references/repository-boundary.md).

### 3. Model the Data Shape

- Create immutable DTOs under `src/IntegrationName/DTO`
- Create enums for closed sets of vendor values
- Use named constructors such as `fromApi()` or `fromResponse()`
- Keep vendor field names at the mapping edge only

Use [typing and mapping](references/typing-and-mapping.md).

### 4. Build the Client Layer

- Create `IntegrationClientInterface` first so the boundary is explicit
- Implement the concrete client with Symfony's scoped `HttpClientInterface`
- Keep the client thin: perform the request, decode the response, normalize transport errors, return raw arrays
- Do not build DTOs, call unrelated services, or perform business decisions in the client

Use [client layer](references/client-layer.md).

### 5. Wire Symfony Services

- Configure one scoped HTTP client per integration
- Bind the concrete client to the interface in `dev` and `prod`
- Bind the stub implementation to the same interface in `test`
- Keep HTTP configuration local to the integration instead of sharing generic mutable clients

Use [Symfony wiring](references/symfony-wiring.md).

### 6. Add a Test Double

- Add a `ClientStub` implementing the same interface.
- Return representative raw payloads from the stub, not DTOs
- Throw integration-specific exceptions from the stub when testing failure paths
- Keep repository tests focused on mapping and boundary behavior

Use [client layer](references/client-layer.md) for the alias-swap pattern.

### 7. Review the Boundary

- Confirm no external code calls the concrete client directly
- Confirm raw arrays stop at the repository boundary
- Confirm DTOs and enums express the vendor payload clearly
- Confirm integration exceptions are the only intentional exceptions crossing the boundary
- Confirm no domain entity or unrelated service is required to decode vendor data

Use [review checklist](references/review-checklist.md).

## Decision Points

- If a vendor field has a stable closed set of values, use an enum. If it is effectively free-form content, keep it as a scalar.
- If multiple repository methods need the same transport call, share a private client helper, not a second public service.
- If transport complexity grows, keep that complexity in the client. DTO creation still belongs in the repository and DTO constructors.
- If a caller asks for raw vendor payloads, prefer adding a DTO or collection instead of leaking arrays across the boundary.
- If an existing integration exposes the client publicly, keep the repository stable first, then hide the client behind it.

## Completion Criteria

- Repository is the only intended entry point for outside callers
- Client returns raw decoded payloads only
- DTOs and enums encapsulate vendor shapes
- Exception types are integration-specific and predictable
- Test environment swaps the client interface to a stub cleanly
- Symfony scoped client configuration is dedicated to the integration
- The namespace stays isolated from domain logic and unrelated services

## References

- [Namespace layout](references/namespace-layout.md)
- [Repository boundary](references/repository-boundary.md)
- [Client layer](references/client-layer.md)
- [Typing and mapping](references/typing-and-mapping.md)
- [Symfony wiring](references/symfony-wiring.md)
- [Review checklist](references/review-checklist.md)
- [Concrete example: endoflife.date](references/endoflife-date-example.md)

## Assets

- [End-of-life skeleton](assets/endoflife-skeleton/README.md)

## Example Prompts

- Create a new Symfony external HTTP API namespace for a JSON REST service using this skill.
- Refactor this integration so only the repository is public and the client returns raw arrays.
- Add a new endpoint to this integration without leaking vendor payloads outside the namespace.
- Review this Symfony API wrapper against the repository, client, DTO, enum, and exception boundaries in this skill.
