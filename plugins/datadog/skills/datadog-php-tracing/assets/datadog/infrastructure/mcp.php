<?php

// Every MCP call shares one HTTP route; this file makes tools distinguishable in APM.

function setDatadogMcpRootResource(): void
{
    $rootSpan = \function_exists('DDTrace\root_span') ? \DDTrace\root_span() : null;
    if (null === $rootSpan) {
        return;
    }

    $toolName = getDatadogSpanTag($rootSpan, 'mcp.tool.name');
    if (\is_string($toolName)) {
        $safeToolName = preg_replace('/[^A-Za-z0-9_.-]+/', '_', $toolName) ?: 'unknown';
        $rootSpan->resource = 'mcp_tool_'.boundedDatadogValue($safeToolName, 100);

        return;
    }

    $requestType = getDatadogSpanTag($rootSpan, 'mcp.request.type');
    if (\is_string($requestType)) {
        $rootSpan->resource = 'mcp_'.str_replace('/', '_', $requestType);
    }
}

/** @param array<string, string> $context */
function setDatadogMcpError(DDTrace\SpanData $span, string $type, string $message, array $context = []): void
{
    $context['mcp.outcome'] = 'error';
    foreach ($context as $key => $value) {
        setDatadogSpanTag($span, $key, $value);
    }
    setDatadogRootContext($context);
    setDatadogError($span, $type, $message);
    setDatadogRootError($type, $message);
}

datadogTraceMethod(
    ApiPlatform\Mcp\Server\Handler::class,
    'handle',
    static function (DDTrace\SpanData $span, array $args, mixed $retval, ?Throwable $exception): void {
        setDatadogOperation($span, 'mcp', 'handle');

        $request = $args[0] ?? null;
        if (!$request instanceof Mcp\Schema\JsonRpc\Request) {
            return;
        }

        $context = [
            'mcp.request.type' => $request::getMethod(),
            'mcp.request.id' => (string) $request->getId(),
        ];

        if ($request instanceof Mcp\Schema\Request\CallToolRequest) {
            // Documented exception to the no-payload rule: debugging agent calls needs the arguments.
            $arguments = json_encode($request->arguments, \JSON_UNESCAPED_UNICODE | \JSON_UNESCAPED_SLASHES);
            $context['mcp.tool.name'] = $request->name;
            $context['mcp.tool.arguments'] = boundedDatadogValue(false === $arguments ? '[unserializable]' : $arguments);
        } elseif ($request instanceof Mcp\Schema\Request\ReadResourceRequest) {
            $context['mcp.resource.uri'] = boundedDatadogValue($request->uri);
        }

        foreach ($context as $key => $value) {
            setDatadogSpanTag($span, $key, $value);
        }
        setDatadogRootContext($context);
        setDatadogMcpRootResource();

        if (null !== $exception) {
            $errorCode = $exception instanceof InvalidArgumentException ? '-32602' : '-32603';
            setDatadogMcpError($span, $exception::class, $exception->getMessage(), ['mcp.error.code' => $errorCode]);

            return;
        }

        // JSON-RPC errors and tool errors travel as successful HTTP responses.
        if ($retval instanceof Mcp\Schema\JsonRpc\Error) {
            setDatadogMcpError($span, Mcp\Schema\JsonRpc\Error::class, $retval->message, [
                'mcp.error.code' => (string) $retval->code,
                'mcp.error.message' => boundedDatadogValue($retval->message),
            ]);

            return;
        }

        if ($retval instanceof Mcp\Schema\JsonRpc\Response && $retval->result instanceof Mcp\Schema\Result\CallToolResult && $retval->result->isError) {
            setDatadogMcpError($span, 'MCP tool error', 'The tool returned an error result.');

            return;
        }

        setDatadogSpanTag($span, 'mcp.outcome', 'success');
        setDatadogRootContext(['mcp.outcome' => 'success']);
    },
);

if (extension_loaded('ddtrace')) {
    // The Symfony integration renames the root span by route after the handler returns.
    \DDTrace\hook_method(
        Symfony\Component\HttpKernel\HttpKernel::class,
        'handle',
        null,
        static function (): void {
            setDatadogMcpRootResource();
        },
    );
}
