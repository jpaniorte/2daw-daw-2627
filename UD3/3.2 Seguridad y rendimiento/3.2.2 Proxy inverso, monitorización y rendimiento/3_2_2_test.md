---
layout: default
title: "Servidores Web — Bloque 3.2.2: Proxy inverso, monitorización y rendimiento (Test)"
permalink: /servidores-web/semana-4/test/
---

# Bloque 3.2.2 — Test de proxy inverso, monitorización y rendimiento

**Módulo:** Despliegue de Aplicaciones Web (0614) · 2º DAW · UD3: Administración de servidores web

## Instrucciones

- 80 preguntas con 4 opciones y **una sola respuesta correcta**.
- Puntuación: acierto **+1** · error **−1/3** · en blanco **0**.
- Nota sobre 10 = (aciertos − errores / 3) × 10 / 80. Si el resultado es negativo, la nota es 0.
- Con esta penalización, responder al azar da de media un 0: si no sabes la respuesta, déjala en blanco.
- Tiempo orientativo: 80 minutos.

## 1. Proxy inverso, `proxy_pass` y cabeceras

**1.** Una empresa pone un servidor delante de sus aplicaciones internas. Los clientes de Internet escriben la dirección del servidor y no saben que detrás hay otros equipos. ¿Qué es?

- A) Un proxy inverso: está del lado de los servidores y el cliente cree hablar con el servidor final.
- B) Un proxy directo: está del lado de los clientes y oculta a los clientes ante los servidores.
- C) Una VPN: cifra el tráfico entre el cliente y la red interna de la empresa que lo recibe.
- D) Un balanceador DNS: reparte nombres entre servidores, pero no peticiones HTTP concretas.

**2.** Un colegio obliga a que todos los ordenadores salgan a Internet a través de un servidor que filtra páginas. ¿Qué tipo de proxy es?

- A) Inverso: porque filtra el tráfico y decide qué páginas pueden verse desde el colegio.
- B) Directo (*forward*): los clientes lo usan para salir; los servidores solo ven al proxy.
- C) Transparente de caché: solo guarda imágenes y las sirve sin consultar al servidor.
- D) Balanceador: reparte a los alumnos entre varios servidores para repartir la carga.

**3.** ¿Cuál **no** es una ventaja de poner Nginx como proxy inverso delante de una aplicación?

- A) Que la aplicación deja de necesitar mantenimiento: el proxy sustituye a su lógica de negocio.
- B) Un único punto con HTTPS y compresión que sirve a varias aplicaciones a la vez.
- C) Poder reiniciar o duplicar la aplicación sin que el cliente llegue a notarlo.
- D) No exponer la aplicación directamente a Internet, sino solo al propio proxy.

**4.** Con `location /con-barra/ { proxy_pass http://app1:80/; }`, una petición `GET /con-barra/x` llega a la aplicación como…

- A) `GET /con-barra/x`: la ruta se conserva siempre tal y como la envió el cliente.
- B) `GET /x`: al llevar `/` tras el puerto, Nginx sustituye el prefijo de la `location`.
- C) `GET /con-barra/`: se descarta el resto de la ruta y solo llega el prefijo.
- D) `GET /x`, pero solo si la `location` es una expresión regular y no un prefijo.

**5.** Con `location /sin-barra/ { proxy_pass http://app1:80; }`, una petición `GET /sin-barra/x` llega a la aplicación como…

- A) `GET /x`: Nginx quita siempre el prefijo de la `location` antes de reenviar.
- B) `GET /`: solo se envía la raíz, y el resto de la ruta se pierde por el camino.
- C) `GET /sin-barra/x`: sin nada tras el puerto, la ruta se envía entera al backend.
- D) Un 404 de Nginx, porque falta la barra final y la `location` no coincide.

**6.** Sin ningún `proxy_set_header`, ¿qué `Host` recibe una aplicación a la que apunta `proxy_pass http://app1:80;` si el cliente pidió `localhost`?

- A) `localhost`: Nginx reenvía siempre el `Host` original que escribió el cliente.
- B) Ninguno: la cabecera se elimina al pasar por el proxy y la aplicación no la recibe.
- C) La IP del cliente, que Nginx coloca en esa cabecera para que la aplicación la use.
- D) `app1`: Nginx envía por defecto el nombre del destino del `proxy_pass`.

**7.** La aplicación detrás del proxy registra siempre la IP `172.18.0.5` como cliente, aunque entran usuarios de toda Internet. ¿Qué falta?

- A) Activar `gzip on;` en el proxy para que los registros de la aplicación incluyan la IP.
- B) Cambiar `listen 443 ssl` por `listen 80` para que el cliente conecte sin intermediarios.
- C) Añadir `proxy_cache` al `location`, de modo que se conserve la IP de cada visitante.
- D) Reenviar la IP del cliente con `X-Real-IP` / `X-Forwarded-For`, y que la aplicación las use.

**8.** Un cliente malicioso envía `X-Forwarded-For: 1.2.3.4`. Nginx tiene `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;`. ¿Qué recibe la aplicación?

- A) `1.2.3.4, <IP real del cliente>`: solo la última entrada es de fiar, la añade tu proxy.
- B) Solo la IP real: Nginx descarta la cabecera falsa antes de añadir la suya al valor.
- C) Solo `1.2.3.4`: el proxy no añade nada si la cabecera llega ya con un valor del cliente.
- D) Un error 400: la cabecera `X-Forwarded-For` está prohibida cuando la envía un cliente.

**9.** ¿Para qué sirve `X-Forwarded-Proto`?

- A) Para indicar la versión de HTTP que usa el backend en la conexión con el proxy.
- B) Para cifrar la conexión entre Nginx y la aplicación cuando el cliente usa HTTPS.
- C) Para elegir qué backend atiende la petición según el protocolo del cliente.
- D) Para decirle a la aplicación si el cliente entró por `http` o por `https`.

**10.** Una aplicación genera enlaces absolutos y todos salen como `http://app1/...` en lugar de `https://alumno.me/...`. ¿Qué dos cabeceras faltan en el proxy?

- A) `X-Real-IP` y `X-Forwarded-For`, que indican de dónde viene la petición del cliente.
- B) `Cache-Control` y `ETag`, que indican cómo debe guardarse la respuesta en la caché.
- C) `Accept-Encoding` y `Content-Encoding`, que negocian la compresión de la respuesta.
- D) `Host` y `X-Forwarded-Proto`.

**11.** `proxy_pass` se escribe dentro de…

- A) Solo en el bloque `http`, y se aplica a todas las rutas de todos los servidores.
- B) Solo dentro de `upstream`, que es donde se declaran los destinos del proxy.
- C) Una `location` (o un `if` dentro de ella): indica a dónde reenviar esas rutas.
- D) Dentro de cualquier directiva `listen`, para reenviar el tráfico de ese puerto.

**12.** En Docker Compose, `proxy_pass http://app1:80;` funciona porque…

- A) Nginx lee el fichero `compose.yaml` y obtiene de él la IP de cada servicio.
- B) El DNS interno de Docker resuelve el nombre del servicio `app1` a la IP de su contenedor.
- C) `app1` es una palabra reservada de Nginx que apunta al primer backend definido.
- D) Docker publica `app1` en el DNS de Internet para que cualquiera pueda resolverlo.

**13.** Una zona con `allow 192.168.0.0/16; deny all;` deja de funcionar al ponerla detrás del proxy: todos reciben 403. ¿Cuál es la causa y la mejor solución?

- A) `allow` no funciona junto a `proxy_pass`, y hay que sustituirlo por `satisfy any`.
- B) El proxy cifra las direcciones IP y hay que descifrarlas antes de aplicar `allow`.
- C) Nginx ve la IP del proxy; hay que filtrar con la IP real (por ejemplo, restringir en el propio proxy).
- D) El 403 viene del backend, y se arregla activando `proxy_cache` en la `location`.

**14.** Para el backend, ¿qué muestra `curl -s http://localhost/ | grep -iE "^(Host|X-Real|X-Forwarded)"` en la práctica, con el proxy bien configurado?

- A) `Host: app1` y ninguna cabecera `X-`, porque `whoami` las elimina al responder.
- B) `Host: localhost`, `X-Forwarded-For`, `X-Forwarded-Proto: http` y `X-Real-Ip` con la IP del cliente.
- C) `Host: localhost` y `X-Forwarded-Proto: https`, aunque la petición haya llegado por HTTP.
- D) Solo `X-Forwarded-For` con la IP del backend, y sin `Host` ni `X-Real-Ip` visibles.

**15.** Con varias capas (cliente → CDN → Nginx → aplicación), `X-Forwarded-For` contendrá…

- A) Solo la IP del último proxy, porque cada uno sobrescribe el valor que recibió.
- B) Solo la IP del cliente, porque los proxies respetan la cabecera sin modificarla.
- C) Una lista `cliente, CDN, ...`: cada proxy añade la IP de quien le habló.
- D) Un hash que ocultan los proxies para que no se conozca la IP real del visitante.

**16.** ¿Qué dos propiedades distinguen al proxy inverso del directo?

- A) Representa a los clientes y son los servidores los que deben configurarlo para usarlo.
- B) Representa a los servidores y el cliente no necesita configurarlo (ni sabe que existe).
- C) Solo funciona con HTTPS y solo puede implementarse con Nginx en un servidor Linux.
- D) Siempre guarda en caché todas las respuestas, y por eso se llama proxy inverso.


## 2. Terminación TLS, 502 y 504

**17.** La **terminación TLS** en el proxy significa que…

- A) Nginx cifra de nuevo cada petición antes de enviarla a la aplicación por la red interna.
- B) Nginx recibe HTTPS, lo descifra y habla HTTP en claro con los backends por la red interna.
- C) La aplicación gestiona el certificado y Nginx solo reenvía los bytes sin descifrarlos.
- D) Se termina la sesión TLS tras cada petición, y el cliente debe repetir el *handshake*.

**18.** Una aplicación detrás de un proxy con terminación TLS redirige a `http://...` después de iniciar sesión. ¿Por qué?

- A) El certificado del proxy ha caducado y la aplicación degrada la sesión a HTTP.
- B) Nginx ha desactivado `ssl_protocols` y la aplicación no puede negociar TLS con el cliente.
- C) `gzip` está activo y la compresión elimina el esquema de las URL de redirección.
- D) Recibe HTTP y no sabe que el cliente usó HTTPS; falta `X-Forwarded-Proto` (y que la aplicación lo respete).

**19.** ¿Por qué es aceptable que el tramo Nginx → aplicación vaya sin cifrar?

- A) Porque HTTP es tan seguro como HTTPS cuando el servidor y la aplicación comparten máquina.
- B) Porque Nginx cifra los datos en la memoria del contenedor antes de enviarlos al backend.
- C) Porque las aplicaciones de ese tramo no manejan datos sensibles ni credenciales de usuario.
- D) Porque es una red interna (por ejemplo, la red de Docker) y no Internet.

**20.** Un cliente recibe un **502 Bad Gateway**. En el log de errores aparece `connect() failed (111: Connection refused) while connecting to upstream`. ¿Qué ha pasado?

- A) El backend ha tardado más de 60 s en responder y Nginx ha cortado la espera.
- B) El certificado del backend ha caducado y Nginx rechaza la conexión por seguridad.
- C) Nginx no ha podido conectar con el backend: no hay nada escuchando en esa dirección y puerto.
- D) El cliente ha enviado una petición demasiado grande y el backend la ha rechazado.

**21.** El log de errores dice `upstream timed out (110: Connection timed out) while reading response header from upstream` y el cliente ve un 504 a los 2 s. ¿Qué directiva has configurado?

- A) `proxy_connect_timeout 2s;`: ese es el tiempo máximo para establecer la conexión.
- B) `keepalive_timeout 2s;`: la conexión con el cliente se cierra tras ese tiempo.
- C) `proxy_read_timeout 2s;`: Nginx espera la respuesta del backend solo 2 s.
- D) `gzip_min_length 2;`: la respuesta es demasiado pequeña para ser comprimida.

**22.** ¿Cuál es la receta de diagnóstico más ordenada ante un error del proxy?

- A) Reiniciar el servidor y, si el fallo persiste, desactivar HTTPS para descartar el certificado.
- B) Aumentar `worker_connections` y volver a probar para ver si cambia la respuesta.
- C) Borrar la caché del navegador y probar desde otro navegador y desde otra red.
- D) Mirar el código (502 o 504), leer el log de errores y comprobar si el backend está vivo y accesible.

**23.** `proxy_pass http://app1:9999/;` apunta a un puerto donde no escucha nada. Pides esa ruta y recibes…

- A) Un 504 a los 60 segundos, porque Nginx espera hasta agotar el tiempo por defecto.
- B) Un 404 de Nginx, porque la ruta del backend no existe en el servidor.
- C) Un 200 con el contenido que Nginx tenga guardado en su caché de respuestas.
- D) Un 502 casi instantáneo, con `Connection refused` en el log de errores.

**24.** Pides `/lento/?wait=5s` a una `location` con `proxy_read_timeout 2s;`. Tarda 2 s y recibe…

- A) 502 Bad Gateway.
- B) 200 OK con la respuesta tardía.
- C) 499 sin respuesta del servidor.
- D) 504 Gateway Timeout.

**25.** En Docker Desktop (Mac) un contenedor **parado** puede hacer que la conexión tarde unos segundos en fallar, en vez de rechazarse al instante. ¿Qué configuración limita el tiempo de espera?

- A) `proxy_read_timeout 2s;`.
- B) `proxy_connect_timeout 2s;`
- C) `expires 2s;`.
- D) `gzip_comp_level 2;`.

**26.** ¿Qué diferencia práctica hay entre un 502 y un 504?

- A) 502: error del cliente en la petición; 504: error de DNS al resolver el backend.
- B) 502: el backend es lento en responder; 504: el backend está caído o parado.
- C) Son sinónimos: Nginx usa uno u otro según la versión de HTTP que negocie.
- D) 502: no se pudo conectar o la respuesta es inválida; 504: el backend no respondió a tiempo.

**27.** Tienes `upstream tienda { server app1:80; server app2:80; }` y `location /app/ { proxy_pass http://tienda/; }` **sin** `proxy_set_header Host`. Un cliente pide `https://localhost/app/`. ¿Qué `Host` recibe la aplicación?

- A) `tienda`: sin `proxy_set_header`, Nginx envía el nombre del destino del `proxy_pass` (aquí, el grupo).
- B) `localhost`: es el `Host` que envió el cliente y Nginx lo reenvía siempre sin tocar.
- C) `app1` o `app2`, según cuál sea el backend que atienda esa petición concreta.
- D) Ninguno: la cabecera se elimina y la aplicación recibe la petición sin `Host`.

**28.** ¿Qué directiva(s) de timeout existen en el proxy de Nginx y qué miden?

- A) Solo `proxy_timeout`, que mide de forma global la duración de la sesión completa.
- B) `gzip_timeout` y `cache_timeout`, que limitan la compresión y la caché del proxy.
- C) `proxy_idle` y `proxy_busy`, que miden el tiempo inactivo y ocupado del backend.
- D) `proxy_connect_timeout` (conectar), `proxy_send_timeout` (enviar) y `proxy_read_timeout` (esperar la respuesta).


## 3. Balanceo de carga

**29.** Con un `upstream` de dos servidores sin más directivas, ¿cómo reparte Nginx las peticiones?

- A) Siempre al primero, y al segundo solo si el primero falla o está sobrecargado.
- B) Por turnos (*round robin*): una a cada servidor, alternando.
- C) Al servidor que tenga menos uso de CPU en el momento de recibir la petición.
- D) Al azar, sin ninguna garantía de que el reparto sea equilibrado entre servidores.

**30.** 20 peticiones a un `upstream` con dos servidores iguales salen 13 y 7 en lugar de 10 y 10. ¿Cuál es la causa más probable y la solución?

- A) Cada *worker* lleva su propia cuenta; se arregla con `zone` en el `upstream` (memoria compartida).
- B) Nginx tiene un fallo de reparto y hay que reinstalarlo para recuperar el equilibrio.
- C) Uno de los backends es más lento, y se arregla activando `gzip` en el proxy.
- D) `ip_hash` está activo por defecto, y por eso las peticiones se agrupan en uno.

**31.** `server app1:80 weight=3;` y `server app2:80;`. De 40 peticiones con `zone`, ¿cuántas recibe `app1`?

- A) 20.
- B) 10.
- C) 30.
- D) 40.

**32.** Las peticiones tienen duraciones muy distintas (unas de 10 ms y otras de 5 s). ¿Qué estrategia ayuda a no saturar un servidor?

- A) `ip_hash`: asigna siempre el mismo servidor a cada cliente según su dirección IP.
- B) `least_conn`: envía cada petición al servidor con menos conexiones activas en ese momento.
- C) `weight=1` en todos los servidores, para que el reparto sea exactamente igual.
- D) `proxy_cache` en todas las rutas, para que no lleguen peticiones lentas al backend.

**33.** Una aplicación guarda la sesión en la **memoria** de cada copia. Con balanceo *round robin*, los usuarios «se desconectan» al azar. ¿Por qué?

- A) Su siguiente petición puede caer en otra copia, que no conoce su sesión.
- B) `round robin` borra las cookies de sesión cuando reparte entre varios servidores.
- C) La sesión solo funciona con HTTP/2, y el balanceo la degrada a HTTP/1.1.
- D) Nginx no reenvía la cabecera `Host`, y las copias rechazan las cookies del cliente.

**34.** ¿Cuál es la solución **buena** (no un parche) al problema de la sesión con varios backends?

- A) Guardar la sesión fuera de las copias (base de datos o Redis) para que sean intercambiables.
- B) Usar `ip_hash` para siempre, de forma que cada cliente vaya siempre al mismo servidor.
- C) Subir `proxy_read_timeout` hasta que la sesión no caduque durante el balanceo.
- D) Desactivar HTTPS en el proxy, para que las cookies lleguen igual a todas las copias.

**35.** ¿Qué problema tiene `ip_hash` cuando mucho tráfico sale por una misma IP (una red de empresa con NAT)?

- A) Se rechazan por tener la misma IP, y reciben un 403 al intentar conectar.
- B) Se les asigna un certificado distinto para que el balanceo pueda diferenciarlos.
- C) Se desactiva la compresión de sus respuestas hasta que cambien de dirección IP.
- D) Todos esos clientes acaban en el mismo backend: el reparto se desequilibra.

**36.** Con `max_fails=2 fail_timeout=10s`, ¿qué hace Nginx cuando un servidor falla dos veces dentro de 10 s?

- A) Lo borra definitivamente del `upstream`, y hay que recargar para volver a añadirlo.
- B) Reinicia el contenedor del servidor automáticamente para intentar recuperarlo.
- C) Duplica las peticiones que van al resto de servidores para compensar el fallo.
- D) Lo aparta durante 10 s y reparte entre los demás servidores.

**37.** ¿Qué diferencia hay entre una comprobación de salud pasiva y una activa?

- A) La pasiva es de pago y la activa es gratuita en Nginx de código abierto.
- B) La pasiva espera a que una petición real falle; la activa sondea periódicamente (`/health`) y es de NGINX Plus.
- C) La pasiva usa UDP para sondear y la activa usa TCP para reintentar peticiones.
- D) No hay diferencia: son dos nombres para la misma comprobación de salud del backend.

**38.** Apagas `app1` y haces 6 peticiones: todas dan 200, y alguna tarda más de lo normal. ¿Qué ha hecho Nginx?

- A) Ha devuelto 200 porque cachea todas las respuestas y no necesita consultar a `app1`.
- B) Ha reiniciado `app1` automáticamente y la petición ha esperado a que volviera.
- C) Ha reintentado con `app2` la petición que falló (`proxy_next_upstream`) y ha apartado `app1` tras `max_fails`.
- D) Ha desactivado el balanceo y ha dejado de repartir entre los dos backends.

**39.** En el log aparece `up=172.18.0.3:80, 172.18.0.2:80` para una sola petición. ¿Qué significa?

- A) Que la petición se ha enviado a los dos backends a la vez para comparar respuestas.
- B) Que el primer backend falló y Nginx reintentó con el segundo.
- C) Que hay dos proxies encadenados y cada uno ha añadido su propia dirección.
- D) Que el cliente tiene dos direcciones IP y Nginx ha anotado las dos en el log.

**40.** ¿Para qué sirve `zone tienda 64k;` dentro de un `upstream`?

- A) Para limitar el tamaño de cada respuesta del backend a un máximo de 64 KB.
- B) Para activar el `proxy_cache` del grupo con 64 KB de memoria de almacenamiento.
- C) Para compartir entre *workers* el estado del grupo (cuentas y fallos).
- D) Para elegir el backend según la zona geográfica desde la que llegue el cliente.

**41.** Tienes tres backends con capacidades distintas: A el doble de potente que B y C. ¿Cómo lo reflejas?

- A) `server A max_fails=2;`, de modo que A acepte el doble de fallos antes de apartarse.
- B) `server A weight=2; server B; server C;`
- C) `ip_hash;`, para que A reciba más clientes distintos que los otros dos servidores.
- D) `server A backup;`, y B y C normales, para que A solo trabaje cuando falten otros.

**42.** Una aplicación necesita que cada cliente vaya siempre al mismo backend sin cambiar la aplicación. Una opción rápida es…

- A) `proxy_cache_valid 200 30s;`, que guarda las respuestas y las sirve al mismo cliente.
- B) `least_conn;`, que lleva siempre al cliente al servidor con menos conexiones abiertas.
- C) `ip_hash;`, sabiendo que reparte peor y falla si ese backend cae.
- D) `gzip on;`, que identifica al cliente por la compresión que ha negociado antes.


## 4. Monitorización

**43.** En el formato `'$remote_addr "$request" $status $body_bytes_sent rt=$request_time ...'`, la línea es `127.0.0.1 "GET /app/ HTTP/2.0" 200 249 rt=0.000 ...`. ¿Con `awk '{print $5}'` qué obtienes?

- A) El tamaño de la respuesta en bytes, porque es el quinto valor de cada línea.
- B) La IP del cliente, porque es el valor que aparece primero en cada línea.
- C) El código de estado (`200`), porque la petición ocupa tres campos.
- D) La versión del protocolo, porque `awk` separa por el carácter de comillas.

**44.** `rt=1.005 urt=1.006`: ¿qué te dice?

- A) Que Nginx tardó 1 s en cifrar la respuesta antes de enviarla al cliente.
- B) Que la caché del proxy ha acertado y ha servido la respuesta en 1 s.
- C) El tiempo total fue 1,005 s y el backend tardó 1,006 s (casi todo el tiempo está en el backend).
- D) Que se han hecho dos peticiones al backend y se ha sumado el tiempo de ambas.

**45.** `rt=0.100 urt=0.002`. ¿Dónde se va casi todo el tiempo?

- A) En el backend, que ha tardado 100 ms en generar la respuesta antes de enviarla.
- B) Fuera del backend: en Nginx o en la red (por ejemplo, un cliente lento recibiendo la respuesta).
- C) En la base de datos, que ha tardado en devolver los datos al backend.
- D) En el DNS, que ha tardado en resolver el nombre del backend en cada petición.

**46.** ¿Qué variable muestra **qué backend** respondió a cada petición?

- A) `$remote_addr`
- B) `$server_name`
- C) `$upstream_addr`
- D) `$host`

**47.** ¿Qué comando cuenta cuántas peticiones hay por código de estado en el formato de la práctica?

- A) `awk '{print $5}' tiempos.log | sort | uniq -c`
- B) `grep -c status tiempos.log`, que cuenta las líneas que contienen la palabra status.
- C) `tail -f tiempos.log`, que sigue el fichero y muestra las líneas según se escriben.
- D) `uniq -c tiempos.log`, que cuenta las líneas repetidas sin extraer ningún campo.

**48.** `goaccess access.log --log-format=COMBINED` sirve para…

- A) Rotar los logs cada día y comprimir los antiguos para ahorrar espacio en disco.
- B) Analizar el log y mostrar un panel con códigos, rutas más pedidas y visitantes.
- C) Comprimir los logs con gzip y enviarlos cifrados al servidor de monitorización.
- D) Cifrar los logs con TLS para que no puedan leerse mientras están almacenados.

**49.** `stub_status` devuelve en la tercera línea tres números: `4039 4039 4039`. ¿Qué son?

- A) CPU, memoria y disco que ha consumido el servidor desde que arrancó el proceso.
- B) Conexiones aceptadas, conexiones gestionadas y peticiones totales.
- C) Peticiones por minuto, por hora y por día que ha recibido el servidor.
- D) Errores 4xx, 5xx y 3xx que ha devuelto el servidor a sus clientes.

**50.** ¿Por qué debe restringirse la página `/estado` con `allow 127.0.0.1; deny all;`?

- A) Porque revela información interna del servidor (conexiones, carga) que no debe ser pública.
- B) Porque consume mucha CPU cada vez que alguien consulta la página de estado.
- C) Porque solo funciona en `localhost` y fallaría en cualquier otra dirección.
- D) Porque expone la clave privada del servidor en la salida que devuelve.

**51.** Desde tu ordenador, `curl -sk https://localhost/estado` da 403, pero dentro del contenedor sí funciona. ¿Por qué?

- A) `-k` bloquea la página `stub_status`, porque ignora el certificado del servidor.
- B) El contenedor tiene otro certificado distinto para las peticiones externas.
- C) El 403 lo genera Docker al detectar peticiones externas hacia el contenedor.
- D) Desde fuera la petición llega con la IP de la puerta de enlace de Docker, no `127.0.0.1`.

**52.** ¿Qué indicadores conviene vigilar en un servidor web?

- A) Solo el número de visitantes únicos y el tamaño total de las páginas servidas.
- B) La temperatura del procesador y el espacio libre del disco de la máquina virtual.
- C) Errores 5xx, tiempo de respuesta y peticiones por segundo (más CPU y red de la VM).
- D) El tamaño del certificado y su fecha de emisión, para anticipar las renovaciones.

**53.** La VM gratuita (serie B) empieza a responder lentísimo tras horas de carga alta. ¿Qué es lo más probable?

- A) Que ha agotado sus créditos de CPU.
- B) Que el certificado del servidor ha caducado y cada conexión debe renegociarse.
- C) Que HSTS está mal configurado y el navegador reintenta conexiones fallidas.
- D) Que Nginx ha llegado a `max_fails` y ha apartado todos los backends del grupo.

**54.** `awk '{print $1}' access.log | sort | uniq -c | sort -rn | head` sirve para…

- A) Ver los códigos de estado más frecuentes entre todas las peticiones del log.
- B) Ver las rutas más lentas según el tiempo que tardó cada petición en servirse.
- C) Ver los backends caídos, según las direcciones que aparecen con errores.
- D) Ver las IP más activas.

**55.** Cambias el `log_format` y añades un campo al principio. Tu `awk '{print $9}'` ya no cuenta bien los códigos. ¿Por qué?

- A) `awk` solo funciona con el formato `combined` y no admite formatos personalizados.
- B) El log se ha cifrado al añadir un campo y `awk` ya no puede leerlo.
- C) Nginx ha reiniciado y ha empezado un fichero de log con otro formato nuevo.
- D) Las posiciones de los campos han cambiado: hay que revisar con una línea real.

**56.** En la práctica no se lee `/var/log/nginx/access.log` con `grep` dentro del contenedor, sino que se define otro fichero. ¿Por qué?

- A) Porque en la imagen oficial, `access.log` y `error.log` son enlaces a la salida estándar.
- B) Porque Nginx no escribe logs en Docker y solo los envía a un servicio externo.
- C) Porque `grep` no existe en la imagen oficial de Nginx y no puede instalarse.
- D) Porque los logs de Nginx están cifrados dentro del contenedor y no se pueden leer.


## 5. Rendimiento y caché

**57.** ¿Qué cabeceras intervienen en la negociación de compresión?

- A) `Cache-Control` y `ETag`, que controlan cuánto tiempo se conserva la respuesta.
- B) `X-Forwarded-For` y `Host`, que indican el origen y el nombre pedido en la petición.
- C) El cliente envía `Accept-Encoding: gzip` y el servidor responde con `Content-Encoding: gzip`.
- D) `Strict-Transport-Security` y `Location`, que fuerzan HTTPS y redirigen al cliente.

**58.** `gzip on;` está activo, pero `foto.jpg` sigue pesando igual. ¿Por qué no tiene sentido comprimirla?

- A) gzip solo funciona con HTTP/1.0, y las imágenes se sirven por HTTP/2 en el servidor.
- B) Los formatos de imagen ya están comprimidos: gzip casi no reduce y gasta CPU.
- C) Las imágenes no pasan por Nginx, sino que las sirve el sistema de ficheros del host.
- D) `gzip_types` bloquea siempre las imágenes por seguridad frente a ataques de compresión.

**59.** Un fichero de texto de 190 890 bytes sale con `Content-Encoding: gzip` en 8 005 bytes. ¿Qué ahorro supone aproximadamente?

- A) Más del 95 %.
- B) Un 50 %.
- C) Un 10 %.
- D) Ninguno: gzip aumenta el tamaño.

**60.** `expires 1h;` en una `location`, ¿qué cabecera produce?

- A) `Cache-Control: max-age=3600` (y `Expires`).
- B) `Cache-Control: no-store`, que impide al navegador guardar nunca el fichero.
- C) `ETag: 1h`, que identifica el fichero durante la hora siguiente a su descarga.
- D) `Content-Encoding: gzip`, que comprime la respuesta durante una hora.

**61.** El navegador tiene el fichero caducado y pregunta con `If-None-Match: "6b0ffb69-9c40"`. El fichero no ha cambiado. ¿Qué responde Nginx?

- A) `200 OK` con el fichero otra vez, porque Nginx siempre reenvía el cuerpo completo.
- B) `404 Not Found`, porque la etiqueta enviada no coincide con ningún fichero.
- C) `304 Not Modified`, sin cuerpo.
- D) `301` con un `Location`, que redirige al navegador a la copia que ya tiene.

**62.** ¿Qué es el `ETag`?

- A) La fecha de caducidad de la caché, a partir de la cual el navegador debe volver a pedirlo.
- B) El tipo MIME del fichero, que el navegador usa para decidir cómo mostrarlo.
- C) Una huella del fichero que permite preguntar si ha cambiado.
- D) La clave de cifrado de la respuesta, que solo conocen el navegador y el servidor.

**63.** Configuras `proxy_cache micache; proxy_cache_valid 200 30s;`. La primera petición a `/cache/` da `X-Cache: MISS` y la segunda `HIT`. ¿Qué ha pasado?

- A) La segunda se ha comprimido y por eso Nginx la ha servido mucho más rápido.
- B) La primera estaba cifrada con TLS y la segunda ya se envió en texto plano.
- C) Ha caducado la primera respuesta y Nginx la ha sustituido por una nueva.
- D) La primera fue al backend y guardó la respuesta; la segunda la sirvió Nginx desde la caché.

**64.** Quieres cachear las respuestas de un backend. ¿Qué **no** deberías cachear en el proxy?

- A) Contenido personalizado por usuario (cesta, perfil) o zonas con `auth_basic`.
- B) Imágenes y hojas de estilo, porque cambian poco y se piden muy a menudo.
- C) Páginas públicas que se actualizan una vez cada hora en el servidor.
- D) Respuestas 200 de una API de lectura pública con los mismos datos para todos.

**65.** `proxy_cache_path /var/cache/nginx keys_zone=micache:10m max_size=50m inactive=10m;` se escribe…

- A) En el contexto `http` (por ejemplo, en un fichero de `conf.d`, fuera de cualquier `server`).
- B) Dentro de la `location /cache/` que va a usar la caché de las respuestas.
- C) Dentro del bloque `upstream`, junto con los servidores del grupo de backends.
- D) En el fichero `compose.yaml`, como un volumen para la caché del contenedor.

**66.** ¿Qué controla `worker_processes auto;`?

- A) El número de backends del `upstream` que atienden las peticiones del proxy.
- B) El número de procesos que atienden peticiones: uno por núcleo de CPU.
- C) El número de conexiones simultáneas que admite cada proceso worker.
- D) El tiempo de vida de la caché antes de que Nginx la renueve de forma automática.

**67.** Con `worker_processes 2;` y `worker_connections 1024;`, ¿cuál es la capacidad aproximada de conexiones simultáneas?

- A) 1 024.
- B) 512.
- C) 2 048.
- D) 3 072.

**68.** `keepalive_timeout 65;` sirve para…

- A) Cerrar las conexiones inactivas del cliente transcurridos 65 milisegundos.
- B) Mantener abierta una conexión para reutilizarla en varias peticiones y evitar repetir TCP/TLS.
- C) Limitar la vida de cada entrada de la caché del proxy a 65 segundos.
- D) Reintentar el reparto entre backends cada 65 segundos si alguno falla.

**69.** Quieres optimizar el rendimiento de una web lenta. ¿Qué proceso es el correcto?

- A) Medir antes, cambiar una sola cosa y medir después en las mismas condiciones.
- B) Activar todas las optimizaciones a la vez y medir al final para ver el resultado total.
- C) Subir `worker_connections` al máximo posible y comprobar si la web responde mejor.
- D) Cambiar de servidor web a uno con mejor fama de rendimiento y comparar los resultados.

**70.** `gzip_min_length 256;` se usa para…

- A) Comprimir solo los ficheros que midan exactamente 256 bytes de tamaño.
- B) No comprimir respuestas diminutas, donde el coste supera el beneficio.
- C) Limitar el tamaño máximo de las respuestas del servidor a 256 bytes.
- D) Reservar 256 bytes de memoria para el búfer de compresión de cada petición.


## 6. Pruebas de carga y Apache

**71.** `ab -n 2000 -c 20 http://localhost/`, ¿qué significan `-n` y `-c`?

- A) `-n`: tiempo en segundos de la prueba; `-c`: cantidad de CPU que usará `ab`.
- B) `-n`: nombre del host al que se lanza la prueba; `-c`: certificado del servidor.
- C) `-n`: número de workers del servidor; `-c`: tamaño de la caché que se usa.
- D) `-n`: total de peticiones (2000); `-c`: peticiones simultáneas (20).

**72.** En la salida de `ab`, ¿qué indica `Failed requests: 37`?

- A) Que el servidor soporta 37 peticiones por segundo como máximo en esa prueba.
- B) Que se han reutilizado 37 conexiones keepalive durante la prueba de carga.
- C) Que se han servido 37 respuestas desde la caché del proxy durante la medida.
- D) Que la medida no es fiable: debe ser 0 para que los resultados valgan.

**73.** `ab` muestra `Requests per second: 3691` sin caché y `6557` con caché. ¿Qué conclusión es la correcta?

- A) La caché no cambia nada: los valores son prácticamente iguales entre las dos pruebas.
- B) El servidor ha pasado a rendir la mitad con la caché activada que sin ella.
- C) La caché ha mejorado el rendimiento un 75 % aprox.; lo importante es comparar en las mismas condiciones.
- D) La medida no sirve, porque los valores cambian en cada ordenador y no son comparables.

**74.** ¿Contra qué servidores es aceptable lanzar `ab`?

- A) Solo contra tu propia máquina o VM; contra servidores ajenos equivale a un ataque de denegación de servicio.
- B) Contra cualquier web pública mientras se usen pocas peticiones simultáneas.
- C) Contra la web del instituto, si se asume que el centro lo permite tácitamente.
- D) Contra servidores de la competencia, para comparar su rendimiento con el propio.

**75.** En la VM gratuita, ¿qué precaución tomas con las pruebas de carga?

- A) Pruebas cortas (por ejemplo, `-n 1000`), porque la VM es pequeña y los créditos de CPU se agotan.
- B) Usar siempre `-c 1000` para forzar la VM al máximo y ver dónde falla antes.
- C) Ejecutarlas sin límite hasta que falle, para conocer la capacidad real del servidor.
- D) No hace falta ninguna: la VM gratuita tiene capacidad de CPU ilimitada en la práctica.

**76.** `Time per request: 5.418 [ms] (mean)` y `0.271 [ms] (mean, across all concurrent requests)` con `-c 20`. ¿Cuál es el tiempo medio de espera de **un cliente**?

- A) 5,418 ms; el segundo valor es el tiempo medio entre peticiones de todo el servidor.
- B) 0,271 ms, porque es el tiempo medio ponderado por la concurrencia de la prueba.
- C) 20 ms, porque es el valor de concurrencia con el que se ha lanzado la prueba.
- D) 5,689 ms, que es la suma de los dos valores que muestra `ab` en el resumen.

**77.** Equivalente en Apache de `proxy_pass` + `proxy_set_header Host $host;`:

- A) `ProxyRequests On` y `RewriteHost`, que activan el proxy directo y el nombre original.
- B) `mod_deflate` y `ExpiresByType`, que activan la compresión y la caché del navegador.
- C) `ProxyPass /app/ http://app1:80/` y `ProxyPreserveHost On`.
- D) `mod_status` y `Require ip`, que activan la página de estado restringida por red.

**78.** En Apache, ¿qué directiva ajusta las cabeceras `Location` de las redirecciones del backend?

- A) `ProxyPassReverse`
- B) `ProxyPass`
- C) `ProxyPreserveHost`
- D) `ProxyTimeout`

**79.** Para comprimir en Apache con el equivalente de `gzip on;` se activa…

- A) `mod_expires` con `ExpiresByType`, que indica la duración de la caché del navegador.
- B) `mod_status`, que muestra la página de estado interna del servidor Apache.
- C) `mod_ssl`, que activa el cifrado TLS en el servidor virtual de Apache.
- D) `mod_deflate` con `AddOutputFilterByType DEFLATE ...`.

**80.** El equivalente en Apache de `stub_status` es…

- A) `mod_deflate`, que comprime las respuestas y expone una página de estadísticas.
- B) `mod_status` (con `SetHandler server-status`), restringido por IP con `Require ip`.
- C) `mod_proxy_balancer`, que reparte las peticiones y muestra el estado del grupo.
- D) `mod_headers`, que añade cabeceras de diagnóstico con el estado del servidor.


## Hoja de respuestas

Nombre: ______________________________________

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| 1: ___ | 2: ___ | 3: ___ | 4: ___ | 5: ___ | 6: ___ | 7: ___ | 8: ___ | 9: ___ | 10: ___ |
| 11: ___ | 12: ___ | 13: ___ | 14: ___ | 15: ___ | 16: ___ | 17: ___ | 18: ___ | 19: ___ | 20: ___ |
| 21: ___ | 22: ___ | 23: ___ | 24: ___ | 25: ___ | 26: ___ | 27: ___ | 28: ___ | 29: ___ | 30: ___ |
| 31: ___ | 32: ___ | 33: ___ | 34: ___ | 35: ___ | 36: ___ | 37: ___ | 38: ___ | 39: ___ | 40: ___ |
| 41: ___ | 42: ___ | 43: ___ | 44: ___ | 45: ___ | 46: ___ | 47: ___ | 48: ___ | 49: ___ | 50: ___ |
| 51: ___ | 52: ___ | 53: ___ | 54: ___ | 55: ___ | 56: ___ | 57: ___ | 58: ___ | 59: ___ | 60: ___ |
| 61: ___ | 62: ___ | 63: ___ | 64: ___ | 65: ___ | 66: ___ | 67: ___ | 68: ___ | 69: ___ | 70: ___ |
| 71: ___ | 72: ___ | 73: ___ | 74: ___ | 75: ___ | 76: ___ | 77: ___ | 78: ___ | 79: ___ | 80: ___ |
