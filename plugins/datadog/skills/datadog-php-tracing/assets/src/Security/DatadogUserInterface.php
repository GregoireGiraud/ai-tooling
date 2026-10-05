<?php

namespace App\Security;

use Symfony\Component\Security\Core\User\UserInterface;

interface DatadogUserInterface extends UserInterface
{
    /**
     * Keys become usr.<key> on the root span, for example name, email, roles, user_type.
     *
     * @return array<string, string>
     */
    public function getDatadogMetadata(): array;
}
