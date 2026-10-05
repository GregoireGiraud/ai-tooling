<?php

namespace App\Security;

use Symfony\Component\EventDispatcher\EventSubscriberInterface;
use Symfony\Component\HttpKernel\Event\RequestEvent;
use Symfony\Component\HttpKernel\KernelEvents;
use Symfony\Component\Security\Core\Authentication\Token\Storage\TokenStorageInterface;
use Symfony\Component\Security\Core\Authentication\Token\SwitchUserToken;

final readonly class SetDatadogUserSubscriber implements EventSubscriberInterface
{
    public function __construct(
        private TokenStorageInterface $tokenStorage,
    ) {
    }

    public static function getSubscribedEvents(): array
    {
        return [KernelEvents::REQUEST => 'onKernelRequest'];
    }

    public function onKernelRequest(RequestEvent $event): void
    {
        if (!$event->isMainRequest() || !\function_exists('DDTrace\set_user')) {
            return;
        }

        $token = $this->tokenStorage->getToken();
        $user = $token?->getUser();
        if (!$user instanceof DatadogUserInterface) {
            return;
        }

        $metadata = $user->getDatadogMetadata();
        if ($token instanceof SwitchUserToken) {
            $metadata['impersonator'] = $token->getOriginalToken()->getUserIdentifier();
        }

        // No propagation: the identifier would travel to downstream services in trace headers.
        \DDTrace\set_user($user->getUserIdentifier(), $metadata, false);
    }
}
