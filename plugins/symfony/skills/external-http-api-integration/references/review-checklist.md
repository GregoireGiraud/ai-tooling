## Review Checklist

Use this when creating or reviewing an integration.

- Is every integration class inside `src/IntegrationName`?
- Is the repository the only service intended for outside callers?
- Does the client return raw decoded arrays rather than DTOs?
- Does the repository map arrays into DTOs and collections?
- Are stable vendor values represented as enums?
- Is there a single namespaced exception type for the integration?
- Is a `ClientStub` bound to the same interface in `test`?
- Is there a dedicated Symfony scoped client for this integration?
- Do vendor field names stop at the mapping layer?
- Can you remove direct client usage from controllers, commands, and managers?

Common smells:

- DTO construction inside the client
- repository methods returning arrays
- external callers catching transport-specific exceptions
- integration code depending on unrelated domain entities to parse payloads
- endpoint paths or vendor field names spread across the application
