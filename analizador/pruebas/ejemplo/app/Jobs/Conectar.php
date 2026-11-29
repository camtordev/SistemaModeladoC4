<?php

namespace App\Jobs;

use Illuminate\Support\Facades\Process;

class Conectar
{
    public function handle($config)
    {
        $comando = "ssh -fN -o ControlMaster=auto $destino";
        Process::run($comando);
        $this->config->set('database.connections.' . $nombre, []);
    }
}
