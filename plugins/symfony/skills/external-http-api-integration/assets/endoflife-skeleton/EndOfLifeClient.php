<?php

declare(strict_types=1);

namespace App\EndOfLife;

use App\EndOfLife\Exception\EndOfLifeErrorCode;
use App\EndOfLife\Exception\EndOfLifeException;
use Symfony\Component\DependencyInjection\Attribute\AsAlias;
use Symfony\Contracts\HttpClient\Exception\TransportExceptionInterface;
use Symfony\Contracts\HttpClient\HttpClientInterface;
use Symfony\Contracts\HttpClient\ResponseInterface;

#[AsAlias(EndOfLifeClientInterface::class, when: ['dev', 'prod'])]
final readonly class EndOfLifeClient implements EndOfLifeClientInterface
{
    public function __construct(private HttpClientInterface $endOfLifeClient)
    {
    }

    public function getProducts(): array
    {
        return $this->request('products');
    }

    public function getProduct(string $slug): array
    {
        return $this->request(sprintf('products/%s', $slug));
    }

    public function getLatestRelease(string $slug): array
    {
        return $this->request(sprintf('products/%s/releases/latest', $slug));
    }

    /**
     * @return array<string, mixed>
     *
     * @throws EndOfLifeException
     */
    private function request(string $path): array
    {
        try {
            $response = $this->endOfLifeClient->request('GET', $path);

            return $this->decode($response);
        } catch (TransportExceptionInterface $exception) {
            throw new EndOfLifeException(
                EndOfLifeErrorCode::NETWORK_ERROR,
                detail: $exception->getMessage(),
                previous: $exception,
            );
        }
    }

    /**
     * @return array<string, mixed>
     *
     * @throws EndOfLifeException
     */
    private function decode(ResponseInterface $response): array
    {
        $statusCode = $response->getStatusCode();

        if (404 === $statusCode) {
            throw new EndOfLifeException(
                EndOfLifeErrorCode::NOT_FOUND,
                detail: 'Upstream 404 body is HTML, not JSON',
                code: 404,
            );
        }

        if (429 === $statusCode) {
            throw new EndOfLifeException(
                EndOfLifeErrorCode::RATE_LIMITED,
                detail: $response->getHeaders(false)['retry-after'][0] ?? null,
                code: 429,
            );
        }

        if (300 <= $statusCode) {
            throw new EndOfLifeException(
                EndOfLifeErrorCode::HTTP_ERROR,
                detail: sprintf('Unexpected HTTP %d', $statusCode),
                code: $statusCode,
            );
        }

        $data = $response->toArray(false);
        if (!is_array($data)) {
            throw new EndOfLifeException(EndOfLifeErrorCode::INVALID_RESPONSE, detail: 'Decoded response is not an array');
        }

        return $data;
    }
}
