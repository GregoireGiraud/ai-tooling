<?php

datadogTraceMethod(
    ApiPlatform\State\ProviderInterface::class,
    'provide',
    function (DDTrace\SpanData $span): void {
        $span->name = 'apiPlatform.provider.provide';
        $span->resource = $this::class.'::provide';
    },
    recurse: true,
);

datadogTraceMethod(
    ApiPlatform\State\ProcessorInterface::class,
    'process',
    function (DDTrace\SpanData $span): void {
        $span->name = 'apiPlatform.processor.process';
        $span->resource = $this::class.'::process';
    },
    recurse: true,
);
