#!/bin/bash
# Build-time fixture: runs as root in the image build. LAB_OUT is the output directory.
echo "built-at-image-time" > "$LAB_OUT/built.txt"
