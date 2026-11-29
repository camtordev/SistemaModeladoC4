<?php

return [
    'slack' => [
        'webhook_url' => env('SLACK_WEBHOOK_URL'),
        'url' => env('SLACK_URL', 'https://slack.com/api'),
    ],
    'postmark' => ['token' => env('POSTMARK_TOKEN')],
];
