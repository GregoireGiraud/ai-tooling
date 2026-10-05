<?php

datadogTraceMethod(
    Symfony\Component\Validator\Validator\ValidatorInterface::class,
    'validate',
    function (DDTrace\SpanData $span): void {
        $span->name = 'symfony.validator.validate';
        $span->resource = $this::class.'::validate';
    },
);

datadogTraceMethod(
    Symfony\Component\Validator\ConstraintValidator::class,
    'validate',
    function (DDTrace\SpanData $span): void {
        $span->name = 'symfony.constraint.validate';
        $span->resource = $this::class.'::validate';
    },
);

datadogTraceMethod(
    Symfony\Component\Security\Core\Authorization\Voter\Voter::class,
    'voteOnAttribute',
    function (DDTrace\SpanData $span): void {
        $span->name = 'symfony.voter.voter';
        $span->resource = $this::class.'::voteOnAttribute';
    },
);

datadogTraceMethod(
    Symfony\Component\Security\Http\AccessToken\AccessTokenHandlerInterface::class,
    'getUserBadgeFrom',
    function (DDTrace\SpanData $span): void {
        $span->name = 'symfony.security.accessToken.getUserBadgeFrom';
        $span->resource = $this::class.'::getUserBadgeFrom';
    },
);
