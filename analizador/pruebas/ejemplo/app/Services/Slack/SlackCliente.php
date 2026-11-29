<?php

namespace App\Services\Slack;

use Illuminate\Support\Facades\Http;

class SlackCliente
{
    private string $baseUrl = 'https://slack.com/api';

    public function enviar(string $texto): void
    {
        $url = config('services.slack.webhook_url');
        Http::post('https://hooks.slack.com/services/x', ['text' => $texto]);
        $url = "https://hub.docker.com/v2/repositories/$repo/tags";
        ldap_connect('ldap://servidor');
    }
}
