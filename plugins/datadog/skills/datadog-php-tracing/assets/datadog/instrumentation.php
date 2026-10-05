<?php

if (!extension_loaded('ddtrace')) {
	return;
}

require_once __DIR__.'/helpers.php';
require_once __DIR__.'/infrastructure.php';
require_once __DIR__.'/domain.php';
