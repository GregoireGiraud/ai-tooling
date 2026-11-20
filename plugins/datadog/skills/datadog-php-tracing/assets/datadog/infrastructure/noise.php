<?php

if (!extension_loaded('ddtrace')) {
    return;
}

// Register after Symfony so the shared dispatch span is dropped before its listeners run.
\DDTrace\install_hook(
    DDTrace\Integrations\Symfony\SymfonyIntegration::class.'::loadSymfony',
    null,
    static function (): void {
        datadogTraceMethod(
            Symfony\Component\EventDispatcher\EventDispatcher::class,
            'dispatch',
            static function (): void {},
            recurse: true,
            prehook: static function (DDTrace\SpanData $span, array $args): ?bool {
                $event = $args[0] ?? null;
                if (!is_object($event)) {
                    return null;
                }

                $eventName = is_string($args[1] ?? null) ? $args[1] : $event::class;
                $shouldDrop = 'debug.security.authorization.vote' === $eventName
                    || 'EasyCorp\\Bundle\\EasyAdminBundle\\Event\\AfterEntityBuiltEvent' === $eventName
                    || str_starts_with($eventName, 'Symfony\\UX\\TwigComponent\\Event\\');

                return $shouldDrop ? false : null;
            },
        );
    },
);
