<?php

datadogTraceMethod(
    Doctrine\ORM\EntityManagerInterface::class,
    'flush',
    static function (DDTrace\SpanData $span): void {
        $span->name = 'doctrine.flush';
    },
);

datadogTraceMethod(
    Doctrine\ORM\EntityManager::class,
    'clear',
    static function (DDTrace\SpanData $span): void {
        $span->name = 'doctrine.clear';
    },
);

datadogTraceMethod(
    Doctrine\ORM\UnitOfWork::class,
    'computeChangeSets',
    static function (DDTrace\SpanData $span): void {
        $span->name = 'doctrine.uow.computeChangeSets';
    },
);
