<?php

function datadogTraceMethod(string $class, string $method, Closure $posthook, bool $recurse = false, bool $whenLimited = false, ?Closure $prehook = null): void
{
    if (!extension_loaded('ddtrace')) {
        return;
    }

    $hook = [
        'posthook' => $posthook,
        'recurse' => $recurse,
        'instrument_when_limited' => $whenLimited ? 1 : 0,
    ];
    if (null !== $prehook) {
        $hook['prehook'] = $prehook;
    }

    \DDTrace\trace_method($class, $method, $hook);
}

/**
 * @param (Closure(DDTrace\SpanData, array<int, mixed>, mixed, ?Throwable, ?object): void)|null $enrich
 */
function traceMethod(string $class, string $method, string $operationPrefix, ?Closure $enrich = null, bool $recurse = false, bool $whenLimited = false): void
{
    datadogTraceMethod(
        $class,
        $method,
        function (DDTrace\SpanData $span, array $args, mixed $retval, ?Throwable $exception) use ($class, $method, $operationPrefix, $enrich): void {
            $instance = isset($this) ? $this : null;

            // Resolved per call so hook registration never autoloads application classes.
            if (null !== $instance && $instance::class !== $class) {
                setDatadogResource($span, $instance::class, $operationPrefix, $method);
            } else {
                setDatadogOperation($span, $operationPrefix, $method);
            }

            if (null !== $enrich) {
                $enrich($span, $args, $retval, $exception, $instance);
            }
        },
        $recurse,
        $whenLimited,
    );
}

function setDatadogOperation(DDTrace\SpanData $span, string $operationPrefix, string $method): void
{
    $span->name = sprintf('app.%s.%s', $operationPrefix, $method);
}

function setDatadogResource(DDTrace\SpanData $span, string $class, string $operationPrefix, string $method): void
{
    setDatadogOperation($span, $operationPrefix, $method);
    $span->resource = $class.'::'.$method;
}

function getDatadogSpanTag(DDTrace\SpanData $span, string $key): ?string
{
    $value = property_exists($span, 'attributes') ? ($span->attributes[$key] ?? null) : ($span->meta[$key] ?? null);

    return is_string($value) ? $value : null;
}

function setDatadogSpanTag(DDTrace\SpanData $span, string $key, string $value): void
{
    if (property_exists($span, 'attributes')) {
        $span->attributes[$key] = $value;

        return;
    }

    $span->meta[$key] = $value;
}

function setDatadogError(DDTrace\SpanData $span, string $type, string $message): void
{
    setDatadogSpanTag($span, 'error.type', $type);
    setDatadogSpanTag($span, 'error.message', $message);
}

/** @param array<string, string> $metadata */
function setDatadogRootContext(array $metadata): void
{
    $rootSpan = \function_exists('DDTrace\root_span') ? \DDTrace\root_span() : null;
    if (null === $rootSpan) {
        return;
    }

    foreach ($metadata as $key => $value) {
        setDatadogSpanTag($rootSpan, $key, $value);
    }
}

function setDatadogRootError(string $type, string $message): void
{
    setDatadogRootContext([
        'error.type' => $type,
        'error.message' => $message,
    ]);
}

function boundedDatadogValue(string $value, int $maxLength = 4096): string
{
    return mb_strimwidth($value, 0, $maxLength, '…');
}
