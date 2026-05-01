<?php

declare(strict_types=1);

namespace App\EndOfLife\Enum;

enum EndOfLifeCategory: string
{
    case Framework = 'framework';
    case Database = 'database';
    case Lang = 'lang';
    case App = 'app';
    case Service = 'service';
    case ServerApp = 'server-app';
    case Os = 'os';
}
