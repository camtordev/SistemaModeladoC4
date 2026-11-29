FROM composer:2 AS dependencias
WORKDIR /app
COPY composer.json ./
RUN composer install --no-dev --no-interaction --optimize-autoloader --no-scripts

FROM php:8.4-cli
WORKDIR /app
COPY --from=dependencias /app/vendor ./vendor
COPY src ./src
COPY public ./public
EXPOSE 8080
# Sin php.ini, el servidor integrado limita la memoria a 128 MB y cada solicitud a 30 s; un
# proyecto grande necesita más. El backend ya limita la espera a 600 s (4.4.7).
CMD ["php", "-d", "memory_limit=1G", "-d", "max_execution_time=0", "-S", "0.0.0.0:8080", "public/index.php"]
