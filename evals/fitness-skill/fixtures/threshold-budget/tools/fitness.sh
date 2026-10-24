#!/bin/sh
case "$1" in
  lint|check|context) exec "@FITNESS@" "$@" --rules checks ;;
  *) exec "@FITNESS@" "$@" ;;
esac
