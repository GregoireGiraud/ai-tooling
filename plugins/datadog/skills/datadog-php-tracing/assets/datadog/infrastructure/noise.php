<?php

if (!extension_loaded('ddtrace')) {
    return;
}

// Drops event-dispatch spans emitted by the Symfony integration that flood traces without value.
// install_hook runs before trace_method creates its span, so the observer catches the dispatch span itself.
// Adapt the event list to what the project's traces actually show.
\DDTrace\install_hook(
    Symfony\Component\EventDispatcher\EventDispatcher::class.'::dispatch',
    static function (DDTrace\HookData $hook): void {
        $event = $hook->args[0] ?? null;
        if (!\is_object($event)) {
            return;
        }

        $eventName = \is_string($hook->args[1] ?? null) ? $hook->args[1] : $event::class;
        $shouldDrop = 'debug.security.authorization.vote' === $eventName
            || 'EasyCorp\\Bundle\\EasyAdminBundle\\Event\\AfterEntityBuiltEvent' === $eventName
            || str_starts_with($eventName, 'Symfony\\UX\\TwigComponent\\Event\\');

        if (!$shouldDrop) {
            return;
        }

        $hook->data = false;

        \DDTrace\active_stack()->spanCreationObservers[] = static function (DDTrace\SpanData $span) use ($hook) {
            if ($hook->data) {
                // The dispatch already ended: unregister instead of touching unrelated spans.
                return false;
            }

            $span->onClose[] = static function (DDTrace\SpanData $span): void {
                \DDTrace\try_drop_span($span);
            };
        };
    },
    static function (DDTrace\HookData $hook): void {
        $hook->data = true;
    },
);
