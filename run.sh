#!/usr/bin/env bash
set -e
python3 -B -m unittest discover -s tests -v
python3 -B -m src.cli examples/spec_tests.json /tmp/uvm_stage1.bin --test
