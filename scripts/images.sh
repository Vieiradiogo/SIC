#!/bin/sh
set -eu
: "${REGISTRY:?Indique o registo e namespace}" "${TAG:?Indique a versão}"
for name in gateway users events registrations notifications; do
  image="$REGISTRY/campus-$name:$TAG"
  case "$name" in
    gateway) docker build -t "$image" gateway ;;
    notifications) docker build -t "$image" services/notifications ;;
    *) docker build -t "$image" -f "services/$name/Dockerfile" . ;;
  esac
  if [ "${1:-}" = "--push" ]; then docker push "$image"; fi
done
