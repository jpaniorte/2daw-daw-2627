#!/usr/bin/env bash
# Construye los artefactos de «Comandas» (v1 y v2, cuatro tecnologías) y los deja,
# con su REQUISITOS.md, en la carpeta handson/ de los bloques 4.1 y 4.2. Después
# genera los zip. Solo necesita Docker.
#
#   ./build.sh            # construye todo
set -euo pipefail
cd "$(dirname "$0")"
RAIZ="$(pwd)"
UD4="$(cd .. && pwd)"
destino() { case "$1" in
  v1) echo "$UD4/4.1 Del artefacto al servidor de aplicaciones" ;;
  v2) echo "$UD4/4.2 Aplicaciones con base de datos detrás del proxy" ;;
esac; }
prefijo() { case "$1" in v1) echo 4_1 ;; v2) echo 4_2 ;; esac; }

for v in v1 v2; do
  OUT="$(destino $v)/handson"
  echo "== $v → $OUT"
  rm -rf "$OUT" && mkdir -p "$OUT"/{java,php,django,dotnet}

  # --- Java: compilar y empaquetar el WAR (con el JDK de la imagen de Tomcat)
  TMP="$(mktemp -d)"; cp -r "java/$v/web/." "$TMP/"
  docker run --rm -v "$RAIZ/java/$v/src:/src:ro" -v "$TMP:/war" -w /war tomcat:10.1-jdk17 bash -c '
    mkdir -p WEB-INF/classes &&
    javac --release 17 -encoding UTF-8 -cp /usr/local/tomcat/lib/servlet-api.jar -d WEB-INF/classes /src/*.java &&
    jar --create --file /war/comandas.war -C /war .' >/dev/null
  mv "$TMP/comandas.war" "$OUT/java/comandas.war"; rm -rf "$TMP"

  # --- PHP: el artefacto es el código fuente
  mkdir -p "$OUT/php/comandas-php" && cp -r "php/$v/." "$OUT/php/comandas-php/"

  # --- Django: código fuente + requirements.txt
  mkdir -p "$OUT/django/comandas-django"
  (cd "django/$v" && tar --exclude='__pycache__' --exclude='staticfiles' -cf - .) | tar -xf - -C "$OUT/django/comandas-django"

  # --- .NET: dotnet publish (framework-dependent)
  docker run --rm -v "$RAIZ/dotnet/$v:/src:ro" -v "$OUT/dotnet:/out" mcr.microsoft.com/dotnet/sdk:8.0 bash -c '
    cp -r /src /tmp/app && cd /tmp/app &&
    dotnet publish -c Release -o /out/comandas-dotnet -p:UseAppHost=false --nologo -v q' >/dev/null
  rm -f "$OUT/dotnet/comandas-dotnet/"*.pdb

  # --- Requisitos de cada artefacto
  for t in java php django dotnet; do cp "requisitos/$v/$t.md" "$OUT/$t/REQUISITOS.md"; done

  # --- Base de datos (v2)
  if [ "$v" = v2 ]; then mkdir -p "$OUT/initdb" && cp bd/01-esquema.sql "$OUT/initdb/"; fi

  # --- zip
  ZIP="$(destino $v)/$(prefijo $v)_handson.zip"
  rm -f "$ZIP"; (cd "$OUT/.." && zip -qr "$ZIP" handson -x '*.DS_Store')
  echo "   $(du -h "$ZIP" | cut -f1)  $ZIP"
done
