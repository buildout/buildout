Change History
**************

.. You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/buildout/buildout/blob/master/doc/ADD-A-NEWS-ITEM.rst

.. towncrier release notes start

6.1.1 (2026-12-18)
------------------

Bug fixes:


- Fix generated scripts having ``develop-eggs`` instead of the source checkout
  in ``sys.path`` for some develop eggs.
  [icemac] (#782)


6.1.0 (2026-11-06)
------------------

Bug fixes:


- Prefer the most specific compatible wheel (e.g. a platform wheel over a
  ``py3-none-any`` wheel of the same version) instead of choosing by download URL.
  A dist from the download cache is now only used if it is as good as the best
  available one, so a wheel on the index wins over a cached sdist; the wheel is
  then cached and used on the next run.
  [icemac] (#780)


Tests:


- Test with latest pip 26.3.  [maurits]
- Test with setuptools 84.2.1.  [maurits]


6.0.2 (2026-10-28)
------------------

Bug fixes:


- Use the normalized package name (PEP 503) to compare versions.
  [@ale-rt] (#775)


6.0.1 (2026-10-15)
------------------

Bug fixes:


- Also hide the deprecation warning when importing the vendored ``pkg_resources``.
  [icemac]
- Fix ``DeprecationWarning`` about ``setDaemon()`` in ``zc.buildout.testing``.
  [icemac]


6.0.0 (2026-10-06)
------------------

New features:


- Add support for python316-319 in conditional section expressions.  [maurits]
- Test on Python 3.15 and setuptools 84.0.0.  [maurits]


Bug fixes:


- Don't show warnings from importing ``pkg_resources``.
  We know it is deprecated, but we have vendorized it.
  [maurits]


Tests:


- Add simple but real test projects.  [maurits]


6.0.0a1 (2026-08-14)
--------------------

Breaking changes:


- Require ``setuptools >= 75.8.2``, up from ``61.0.0``.
  That release fixed ``pkg_resources.WorkingSet.find`` to consider several
  spellings of a requirement name, which is what most of buildout's remaining
  ``setuptools`` compatibility code worked around.
  Consequently the following patches are gone from ``zc.buildout.patches``:
  ``patch_pkg_resources_working_set_find`` (back-ported the 75.8.2 fix),
  ``patch_interpret_distro_name`` (only needed below setuptools 70, and
  already inoperative because it imported a module that had been renamed)
  and ``patch_Distribution`` (disabled for years).

  Require ``pip >= 25.0``, and test only against the latest pip release of
  each year.

  Require Python 3.10 as a minimum; 3.9 is out of security support.
  Use Python 3.13 instead of 3.10 for the CI jobs that vary something other
  than the Python version.

  See `issue 755 <https://github.com/buildout/buildout/issues/755>`_. (#755)


New features:


- Vendor ``pkg_resources`` from setuptools 81.0.0 (the last release that
  contained it) as ``zc.buildout._vendor.pkg_resources`` and install it as
  ``sys.modules['pkg_resources']`` when ``zc.buildout`` is imported.
  Buildout, recipes and extensions keep using the ``pkg_resources`` API
  inside a buildout run without needing setuptools to provide it.
  See `issue 685 <https://github.com/buildout/buildout/issues/685>`_. (#685)
- Lifted the ``setuptools < 82`` restriction: both the ``setuptools``
  requirement of ``zc.buildout`` and the automatic constraint applied to an
  unpinned ``setuptools`` during installs are gone, thanks to the vendored
  ``pkg_resources`` copy.  Environments can now use setuptools 82 and later,
  including 83.0.0 which fixes the published vulnerability PYSEC-2026-3447
  (GHSA-h35f-9h28-mq5c).  Exception: distributions using
  pkg_resources-style namespace packages preferably get ``setuptools < 82``
  added to their working set (unless setuptools is pinned), because their
  generated scripts import ``pkg_resources`` at script run time.  When no
  such setuptools version is available, buildout falls back to the
  installed one.
  See `issue 750 <https://github.com/buildout/buildout/issues/750>`_. (#750)


Bug fixes:


- Fix support for PEP 660 develop packages (pyproject.toml only) by preserving .dist-info and processing .pth files. (pep660)


Tests:


- Fix detecting Windows in our ``prepare.sh`` script.  [maurits]
- Fix script tests.  [maurits]
- Test with ``pip`` 26.1.2.  [maurits]
- Update GitHub workflow action versions.  [maurits]


5.2.0 (2026-04-29)
------------------

New features:


- Restrict ``setuptools`` to less than 82 if it is not pinned.
  When ``zc.buildout`` checks if it should upgrade itself or ``setuptools``, under some circumstances this could lead to a too new ``setuptools`` version getting installed.
  [maurits]


Tests:


- Test with ``pip`` 26.1.  [maurits]


5.1.3 (2026-03-06)
------------------

Bug fixes:


- Replace 4 bare except clauses with except Exception.
  [haosenwang1018]


5.1.2 (2026-02-10)
------------------

Bug fixes:


- Accept ``setuptools`` 81.
  Require ``setuptools<82``.
  [maurits]


5.1.1 (2025-11-25)
------------------

Bug fixes:


- Store buildout index url in the installer, so pip can use it.  [maurits] (#731)
- When installing packages in development, treat the name as a file uri.
  Otherwise ``pip install -e package_name`` will look on PyPI, instead of a local ``package_name`` directory.
  [maurits] (#734)


5.1.0 (2025-11-20)
------------------

New features:


- Support Python 3.14.  No changes were needed.
  [maurits] (#314)
- Warn when old-style namespaces are used in packages under development.
  [maurits] (#729)


Bug fixes:


- Require ``setuptools<81``.
  We need the ``pkg_resources`` module which is scheduled for removal in 81.
  [maurits] (#81)


5.0.0 (2025-11-12)
------------------

Tests:


- Test with ``pip`` 25.3. (#727)


5.0.0a3 (2025-09-24)
--------------------

Bug fixes:


- Fix logic in detecting namespace init files for deletion.  [maurits] (#720)


5.0.0a2 (2025-09-11)
--------------------

Bug fixes:


- Fix reading metadata files from dist-info in Windows.  [maurits] (#722)


5.0.0a1 (2025-09-11)
--------------------

Breaking changes:


- Install development eggs (editable installs) using pip.
  Theoretically this means that you could develop a package that uses for example ``hatchling`` as build system.
  In practice this does not work yet, but the foundation is there.
  [maurits] (#676)
- Install all namespace packages as native namespaces.  [maurits] (#676)
- Store eggs in a sub directory: ``eggs/v5``.
  Or with abi tags for example: ``eggs/v5/cp313``.
  [maurits] (#676)
- Install most packages with pip, with only rare exceptions.  [maurits] (#676)
- The ``zc.buildout`` package itself uses native namespaces now.  [maurits] (#676)
- Require at least ``setuptools`` version 61.0.0.
  This is needed due to the changes in the test setup.
  [maurits]


Tests:


- The tests have mostly been changed to use wheels instead of eggs, so they more closely resemble real life.  [maurits] (#676)
- Removed inactive tests for no longer existing ``bootstrap.py``.
  [maurits]
- Split the ``buildout.txt`` test file into multiple files.
  [maurits]


4.1.12 (2025-06-11)
-------------------

Bug fixes:


- Fix error ``get_win_launcher`` not found on Windows on setuptools 80.3+.
  [maurits] (#713)


4.1.11 (2025-06-11)
-------------------

Bug fixes:


- Fix development installs to still work when using setuptools 80.0.0.
  From then on, setuptools internally calls ``pip install --editable``.
  Note that "distutils scripts" can no longer be detected with setuptools 80.
  This seems an ancient technology, and probably hardly used.
  [maurits] (#708)
- Use a copy of ``package_index.py`` from ``setuptools`` 80.2.0.
  This fixes compatibility with ``setuptools`` 80.3.0 where this module was removed.
  Merged some of our patches into this copy.
  [maurits] (#710)


4.1.10 (2025-05-21)
-------------------

Bug fixes:


- Override `pkg_resources.Environment.can_add` to have better results on Mac.
  Without this, a freshly created Mac-specific egg may not be considered compatible.
  This can happen when the Python you use was built on a different Mac OSX version.
  [maurits] (#609)


4.1.9 (2025-04-09)
------------------

Bug fixes:


- Fix accidental changes to ``PYTHONPATH`` in ``os.environ`` when calling ``pip install``.
  [xavth] (#639)


Tests


- Use ``wheel`` 0.45.1 when testing with ``setuptools`` older than 70.1.0.
  Otherwise, when combining an older ``setuptools`` with a newer ``wheel`` version, the ``bdist_wheel`` command exists in neither of these packages.
  [maurits] (#705)


4.1.8 (2025-04-09)
------------------

Bug fixes:


- Use the canonical name of a package when checking for a version constraint.
  [maurits] (#689)
- Get actual project name from dist.
  Use this for naming the egg that gets created after installing a wheel or after doing a pip install of a source dist.
  [maurits] (#695)
- Log all http errors when processing package url.
  [maurits] (#1013)


4.1.7 (2025-04-08)
------------------

Bug fixes:


- Prevent getting package pages twice.
  Since version 4.1.5 we first request normalized package url on PyPI servers, but a subsequent check needed a fix.
  [maurits] (#634)
- No longer recompile py files if we moved the dist.
  This code was never updated for Python 3, where the `.pyc` files are in a `__pycache__` directory, so it had no effect.
  [maurits] (#699)
- Require at least `packaging` version 23.2.
  Needed because we use the `utils.is_normalized_name` function.
  [maurits] (#700)


4.1.6 (2025-04-03)
------------------

Tests


- While creating sample packages for testing, mostly create wheels instead of eggs.
  For the sample source distributions, create ``tar.gz`` instead of ``zip`` files.
  Then our package index for testing is more like the actual PyPI.
  [maurits] (#675)


4.1.5 (2025-03-31)
------------------

Bug fixes:


- Implement PEP 503: request normalized package url on PyPI servers.
  [andreclimaco] (#634)
- Install ``wheel`` before ``setuptools`` when checking if an upgrade and restart are needed.
  [maurits] (#691)


4.1.4 (2025-03-07)
------------------

Bug fixes:


- If needed, copy and rename wheels before making an egg out of them.
  This helps for wheels of namespace packages created with ``setuptools`` 75.8.1 or higher.
  For namespace package we need a dot instead of an underscore in the resulting egg name.
  [maurits] (#686)


4.1.3 (2025-03-05)
------------------

Bug fixes:


- Patch the ``find`` method from ``pkg_resources.WorkingSet``.
  Let this use the code from ``setuptools`` 75.8.2, if the currently used version is older.
  This is better at finding installed distributions.
  But don't patch ``setuptools`` versions older than 61: the new version of the method would give an error there.
  [maurits] (#682)


4.1.2 (2025-03-05)
------------------

Bug fixes:


- Fix error finding the ``zc.buildout`` distribution when checking if we need to upgrade/restart.
  This depends on your ``setuptools`` version.
  [maurits] (#681)


4.1.1 (2025-03-04)
------------------

Bug fixes:


- Fix error adding minimum ``zc.buildout`` version as requirement.
  [maurits] (#679)


4.1 (2025-03-04)
----------------

New features:


- In the ``ls`` testing method, add keyword argument ``lowercase_and_sort_output``.
  The default is False, so no change.
  When true, as the name says, it sorts the output by lowercase, and prints it lowercase.
  We need this in one test because with ``setuptools`` 75.8.1 we no longer have a filename ``MIXEDCASE-0.5-pyN.N.egg``, but ``mixedcase-0.5-pyN.N.egg``.
  [maurits] (#7581)


Bug fixes:


- When trying to find a distribution for ``package.name``, first try the normalized name (``package_name``).
  This fixes an error finding entry points for namespace packages.
  The error is: ``TypeError: ('Expected str, Requirement, or Distribution', None)``.
  [maurits] (#7581)


Development:


- Test with latest ``setuptools`` 75.8.2 and with ``pip`` 25.0.1.
  Note that ``setuptools`` 75.8.1 can be troublesome and should be avoided.
  [maurits] (#7581)


4.0 (2025-01-30)
----------------

Breaking changes:


- Drop Python 3.8 support.  Require 3.9 as minimum. (#38)


Development:


- Test against `setuptools == 75.6.0`. (#671)


4.0.0a1 (2024-10-22)
--------------------

Breaking changes:


- Add dependency on ``packaging``.  This gets rid of ugly compatibility code.
  [maurits] (#38)
- Require ``setuptools >= 49.0.0``.
  This is the first version that supports PEP 496 environment markers, for example ``demo ==0.1; python_version < '3.9'``.
  An earlier change had ``setuptools >= 42.0.2``, otherwise we got ImportErrors.
  Also, since this is higher than 38.2.3, we are sure to have support for wheels.
  Remove support for ``distribute``, which was probably already broken.
  [maurits] (#38)
- Drop support for Python 2.  Require Python 3.8 as minimum.
  [maurits] (#38)


New features:


- Support Python 3.12 and 3.13.
  This only needed a few test fixes.
  [maurits] (#38)
