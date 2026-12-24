=================
 pySerial  |docs|
=================

Overview
========
This module encapsulates the access for the serial port. It provides backends
for Python_ running on Windows, OSX, Linux, and BSD (possibly any POSIX compliant
system). The module named "serial" automatically selects the
appropriate backend.

- Project Homepage: https://github.com/pyserial/pyserial
- Download Page: https://pypi.org/project/pyserial/

BSD license, (C) 2001-2020 Chris Liechti <cliechti@gmx.net>


Documentation
=============
For API documentation, usage and examples see files in the "documentation"
directory.  The ".rst" files can be read in any text editor or being converted to
HTML or PDF using Sphinx_. An HTML version is online at
https://pyserial.readthedocs.io/en/latest/

Examples
========
Examples and unit tests are in the directory examples_.


Installation
============
``pip install pyserial`` should work for most users.

Detailed information can be found in `documentation/pyserial.rst`_.

Windows installers are also available (see download link above).

or

To install this package with conda run:   

``conda install -c conda-forge pyserial``   

conda builds are available for linux, mac and windows.

.. _`documentation/pyserial.rst`: https://github.com/pyserial/pyserial/blob/master/documentation/pyserial.rst#installation
.. _examples: https://github.com/pyserial/pyserial/blob/master/examples
.. _Python: https://www.python.org/
.. _Sphinx: https://www.sphinx-doc.org/
.. |docs| image:: https://readthedocs.org/projects/pyserial/badge/?version=latest
   :target: https://pyserial.readthedocs.io/
   :alt: Documentation


Portfolio fork: serial bench diagnostics
----------------------------------------
This is a personal fork of upstream pySerial, not the official distribution.
All upstream authorship, documentation, and BSD-3-Clause licensing remain intact.
The AI-assisted addition is a bounded binary loopback diagnostic and its tests.

From the repository root::

    python3 -m examples.bench_loopback --rounds 5 --size 64
    python3 -m unittest discover -s test -p test_bench_loopback.py -v

The default loop:// backend exercises pySerial without hardware. The diagnostic
checks exact byte equality, detects short writes/reads, reports per-round elapsed
time in JSON, and stops on the first failed transaction. For a physical test port,
use --port only after confirming a dedicated loopback fixture and compatible
electrical levels; the program sends binary data. No physical hardware was used
in the initial validation. This is a fork-only example, not an upstream merge.
