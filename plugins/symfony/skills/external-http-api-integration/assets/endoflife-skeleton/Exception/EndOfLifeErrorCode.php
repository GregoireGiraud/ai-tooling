<?php

declare(strict_types=1);

namespace App\EndOfLife\Exception;

enum EndOfLifeErrorCode: string
{
    case NETWORK_ERROR = 'network_error';
    case HTTP_ERROR = 'http_error';
    case RATE_LIMITED = 'rate_limited';
    case NOT_FOUND = 'not_found';
    case INVALID_RESPONSE = 'invalid_response';
    case UNKNOWN_PRODUCT = 'unknown_product';
}
