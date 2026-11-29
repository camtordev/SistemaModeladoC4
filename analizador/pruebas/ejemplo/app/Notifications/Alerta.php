<?php

namespace App\Notifications;

use Illuminate\Notifications\Notification;
use Illuminate\Contracts\Queue\ShouldQueue;

class Alerta extends Notification implements ShouldQueue
{
    public function toSlack($n) {}
    public function toMail($n) {}
}
