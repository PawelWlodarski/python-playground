#!/usr/bin/env bash

set -e

if [ "$#" -eq 0 ]; then
    set -- -pql
fi

manim "$@" src/visualisations/tokenisations/scala_tokenisation_example.py ByteLevelBPE