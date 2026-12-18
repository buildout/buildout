import unittest
import zc.buildout.testing
import os
import time

class TestPEP660(unittest.TestCase):

    def setUp(self):
        self.globs = {}
        zc.buildout.testing.buildoutSetUp(self)
        self.mkdir = self.globs['mkdir']
        self.write = self.globs['write']
        self.system = self.globs['system']

    def tearDown(self):
        zc.buildout.testing.buildoutTearDown(self)

    def test_develop_pep660(self):
        os.environ['BUILDOUT_TESTING_SHOW_PEP660'] = '1'
        try:
            # Create a PEP 660 compliant package (pyproject.toml only)
            self.mkdir('pep660_pkg')
            self.mkdir('pep660_pkg', 'src')
            self.mkdir('pep660_pkg', 'src', 'pep660_pkg')
            self.write('pep660_pkg', 'src', 'pep660_pkg', '__init__.py', 'def main(): print("Hello from PEP 660")')
            self.write('pep660_pkg', 'pyproject.toml', """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "pep660_pkg"
version = "0.1.0"
""")

            self.write('buildout.cfg', """
[buildout]
develop = pep660_pkg
parts =
""")

            output = self.system(os.path.join('bin', 'buildout'))
            
            self.assertIn("Develop: ", output)
            self.assertIn("pep660_pkg", output)
            
            # Check develop-eggs
            dev_eggs = os.listdir('develop-eggs')
            
            # Check if there is any .dist-info
            dist_infos = [d for d in dev_eggs if d.endswith('.dist-info')]
            self.assertGreater(len(dist_infos), 0, "Metadata should be present after fix")

            # Check if there is any .pth
            pths = [d for d in dev_eggs if d.endswith('.pth')]
            self.assertGreater(len(pths), 0, ".pth file should be present after fix")
            
            # Now verify that buildout process itself can import it if we add it to sys.path
            import sys
            sys.path.insert(0, os.path.abspath('develop-eggs'))
            # We need to process the .pth files
            import site
            site.addsitedir(os.path.abspath('develop-eggs'))
                 
            try:
                import pep660_pkg
                # Success
            except ImportError:
                self.fail("Could not import pep660_pkg after processing .pth files")
        finally:
            if 'BUILDOUT_TESTING_SHOW_PEP660' in os.environ:
                del os.environ['BUILDOUT_TESTING_SHOW_PEP660']

    def test_develop_setuptools_script_path(self):
        """Scripts get the source checkout on sys.path, not develop-eggs.

        See https://github.com/buildout/buildout/issues/782
        The directory name sorts before 'develop-eggs' on purpose: we used
        to pick the dist with the alphabetically higher location.
        """
        zc.buildout.testing.install_develop('zc.recipe.egg', self)
        self.mkdir('aaa_pkg')
        self.mkdir('aaa_pkg', 'aaa_pkg')
        self.write('aaa_pkg', 'aaa_pkg', '__init__.py',
                   'def main(): print("Hello from aaa_pkg")\n')
        self.write('aaa_pkg', 'setup.py', """
from setuptools import setup
setup(
    name='aaa_pkg',
    version='1.0',
    packages=['aaa_pkg'],
    entry_points={'console_scripts': ['aaa = aaa_pkg:main']},
)
""")
        self.write('buildout.cfg', """
[buildout]
develop = aaa_pkg
parts = aaa

[aaa]
recipe = zc.recipe.egg
eggs = aaa_pkg
""")
        output = self.system(os.path.join('bin', 'buildout'))
        self.assertIn("Generated script", output)

        script_name = 'aaa-script.py' if zc.buildout.WINDOWS else 'aaa'
        with open(os.path.join('bin', script_name)) as f:
            script = f.read()
        # The script contains the paths as repr and, on Windows, in lower
        # case, so check it that way:
        def in_script(path):
            return repr(os.path.normcase(os.path.realpath(path)))

        self.assertIn(in_script('aaa_pkg'), script)
        self.assertNotIn(in_script('develop-eggs'), script)
        self.assertIn('Hello from aaa_pkg',
                      self.system(os.path.join('bin', 'aaa')))

        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, [])

    def test_develop_setuptools_package_dir_script_path(self):
        """Scripts can import a setuptools package with a custom package_dir.

        The .pth file and the .egg-info both point to 'lib', so the egg-link
        does too, and nothing needs to be copied to develop-eggs.
        """
        zc.buildout.testing.install_develop('zc.recipe.egg', self)
        self.mkdir('bbb_pkg')
        self.mkdir('bbb_pkg', 'lib')
        self.mkdir('bbb_pkg', 'lib', 'bbb_pkg')
        self.write('bbb_pkg', 'lib', 'bbb_pkg', '__init__.py',
                   'def main(): print("Hello from bbb_pkg")\n')
        self.write('bbb_pkg', 'setup.py', """
from setuptools import setup
setup(
    name='bbb_pkg',
    version='1.0',
    package_dir={'': 'lib'},
    packages=['bbb_pkg'],
    entry_points={'console_scripts': ['bbb = bbb_pkg:main']},
)
""")
        self.write('buildout.cfg', """
[buildout]
develop = bbb_pkg
parts = bbb

[bbb]
recipe = zc.recipe.egg
eggs = bbb_pkg
""")
        output = self.system(os.path.join('bin', 'buildout'))
        self.assertIn("Generated script", output)
        self.assertIn('Hello from bbb_pkg',
                      self.system(os.path.join('bin', 'bbb')))
        with open(os.path.join('develop-eggs', 'bbb_pkg.egg-link')) as f:
            self.assertEqual(
                f.read().splitlines(),
                [os.path.realpath(os.path.join('bbb_pkg', 'lib')), '..'])
        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, [])

    def test_develop_setuptools_finder_is_kept(self):
        """The .pth file and finder are copied, even when the metadata is not.

        With more than one package_dir, setuptools uses a finder instead of
        a .pth file with a path.  Buildout itself uses it.
        """
        zc.buildout.testing.install_develop('zc.recipe.egg', self)
        self.mkdir('ggg_pkg')
        self.mkdir('ggg_pkg', 'src')
        self.mkdir('ggg_pkg', 'src', 'ggg_pkg')
        self.mkdir('ggg_pkg', 'extra')
        self.write('ggg_pkg', 'src', 'ggg_pkg', '__init__.py',
                   'def main(): print("Hello from ggg_pkg")\n')
        self.write('ggg_pkg', 'extra', '__init__.py', '')
        self.write('ggg_pkg', 'setup.py', """
from setuptools import setup
setup(
    name='ggg_pkg',
    version='1.0',
    package_dir={'': 'src', 'extra': 'extra'},
    packages=['ggg_pkg', 'extra'],
    entry_points={'console_scripts': ['ggg = ggg_pkg:main']},
)
""")
        self.write('buildout.cfg', """
[buildout]
develop = ggg_pkg
parts = ggg

[ggg]
recipe = zc.recipe.egg
eggs = ggg_pkg
""")
        self.system(os.path.join('bin', 'buildout'))

        dev_eggs = os.listdir('develop-eggs')
        self.assertEqual(
            [d for d in dev_eggs if d.endswith('.dist-info')], [])
        self.assertEqual(
            [d for d in dev_eggs if d.endswith('.pth')],
            ['__editable__.ggg_pkg-1.0.pth'])
        self.assertIn('__editable___ggg_pkg_1_0_finder.py', dev_eggs)
        self.assertIn('Hello from ggg_pkg',
                      self.system(os.path.join('bin', 'ggg')))

    def test_develop_setuptools_unrelated_src_dir(self):
        """A `src` directory in the project does not have to contain the code.

        It could contain the checkouts of mr.developer.
        See https://github.com/buildout/buildout/issues/782
        """
        zc.buildout.testing.install_develop('zc.recipe.egg', self)
        self.mkdir('ccc_pkg')
        self.mkdir('ccc_pkg', 'src')
        self.mkdir('ccc_pkg', 'ccc_pkg')
        self.write('ccc_pkg', 'ccc_pkg', '__init__.py',
                   'def main(): print("Hello from ccc_pkg")\n')
        self.write('ccc_pkg', 'setup.py', """
from setuptools import setup
setup(
    name='ccc_pkg',
    version='1.0',
    packages=['ccc_pkg'],
    entry_points={'console_scripts': ['ccc = ccc_pkg:main']},
)
""")
        self.write('buildout.cfg', """
[buildout]
develop = ccc_pkg
parts = ccc

[ccc]
recipe = zc.recipe.egg
eggs = ccc_pkg
""")
        self.system(os.path.join('bin', 'buildout'))

        with open(os.path.join('develop-eggs', 'ccc_pkg.egg-link')) as f:
            self.assertEqual(
                f.read().splitlines(), [os.path.realpath('ccc_pkg'), '.'])
        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, [])
        self.assertIn('Hello from ccc_pkg',
                      self.system(os.path.join('bin', 'ccc')))

    def test_develop_hatchling_unrelated_src_dir(self):
        """An unrelated `src` directory is ignored for other backends, too."""
        self.mkdir('ddd_pkg')
        self.mkdir('ddd_pkg', 'src')
        self.mkdir('ddd_pkg', 'ddd_pkg')
        self.write('ddd_pkg', 'ddd_pkg', '__init__.py', '')
        self.write('ddd_pkg', 'pyproject.toml', """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "ddd_pkg"
version = "1.0"
""")
        self.write('buildout.cfg', """
[buildout]
develop = ddd_pkg
parts =
""")
        self.system(os.path.join('bin', 'buildout'))

        with open(os.path.join('develop-eggs', 'ddd_pkg.egg-link')) as f:
            self.assertEqual(
                f.read().splitlines(), [os.path.realpath('ddd_pkg'), '.'])

    def test_develop_hatchling_dev_mode_dirs_and_unrelated_src_dir(self):
        """The .pth path wins, also when it is neither the project nor `src`.
        """
        self.mkdir('fff_pkg')
        self.mkdir('fff_pkg', 'src')
        self.mkdir('fff_pkg', 'lib')
        self.mkdir('fff_pkg', 'lib', 'fff_pkg')
        self.write('fff_pkg', 'lib', 'fff_pkg', '__init__.py', '')
        self.write('fff_pkg', 'pyproject.toml', """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "fff_pkg"
version = "1.0"

[tool.hatch.build]
dev-mode-dirs = ["lib"]

[tool.hatch.build.targets.wheel]
packages = ["lib/fff_pkg"]
""")
        self.write('buildout.cfg', """
[buildout]
develop = fff_pkg
parts =
""")
        self.system(os.path.join('bin', 'buildout'))

        with open(os.path.join('develop-eggs', 'fff_pkg.egg-link')) as f:
            self.assertEqual(
                f.read().splitlines(),
                [os.path.realpath(os.path.join('fff_pkg', 'lib')), '..'])

    def test_develop_ignores_stale_egg_info(self):
        """A stale .egg-info in the source checkout does not hide the metadata.

        It could be left over from the time before the project switched to
        another build backend.
        """
        self.mkdir('stale_pkg')
        self.mkdir('stale_pkg', 'stale_pkg')
        self.write('stale_pkg', 'stale_pkg', '__init__.py', '')
        self.mkdir('stale_pkg', 'stale_pkg.egg-info')
        self.write('stale_pkg', 'stale_pkg.egg-info', 'PKG-INFO',
                   'Metadata-Version: 2.1\nName: stale_pkg\nVersion: 1.0\n')
        self.write('stale_pkg', 'pyproject.toml', """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "stale_pkg"
version = "2.0"
""")
        self.write('buildout.cfg', """
[buildout]
develop = stale_pkg
parts =
""")
        self.system(os.path.join('bin', 'buildout'))

        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, ['stale_pkg-2.0.dist-info'])

    def write_old_egg_info(self, *path):
        """Write an .egg-info, which looks like it was built an hour ago."""
        name, version = path[-1][:-len('.egg-info')], '1.0'
        self.mkdir(*path)
        self.write(*path, 'PKG-INFO',
                   f'Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n')
        an_hour_ago = time.time() - 3600
        for target in [os.path.join(*path, 'PKG-INFO'), os.path.join(*path)]:
            os.utime(target, (an_hour_ago, an_hour_ago))

    def test_develop_ignores_stale_egg_info_same_version(self):
        """A stale .egg-info with the current version does not hide metadata.

        This can happen with a version like 1.0.dev0, which stays the same
        while the project switches to another build backend.
        """
        self.mkdir('stale_pkg')
        self.mkdir('stale_pkg', 'stale_pkg')
        self.write('stale_pkg', 'stale_pkg', '__init__.py', '')
        self.write_old_egg_info('stale_pkg', 'stale_pkg.egg-info')
        self.write('stale_pkg', 'pyproject.toml', """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "stale_pkg"
version = "1.0"
""")
        self.write('buildout.cfg', """
[buildout]
develop = stale_pkg
parts =
""")
        self.system(os.path.join('bin', 'buildout'))

        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, ['stale_pkg-1.0.dist-info'])

    def test_develop_setuptools_stale_egg_info_in_project_root(self):
        """A stale .egg-info in the project root does not hide the src-layout.

        It could be left over from the time before the project moved its
        code to `src`.
        """
        zc.buildout.testing.install_develop('zc.recipe.egg', self)
        self.mkdir('eee_pkg')
        self.mkdir('eee_pkg', 'src')
        self.mkdir('eee_pkg', 'src', 'eee_pkg')
        self.write('eee_pkg', 'src', 'eee_pkg', '__init__.py',
                   'def main(): print("Hello from eee_pkg")\n')
        self.write_old_egg_info('eee_pkg', 'eee_pkg.egg-info')
        self.write('eee_pkg', 'setup.py', """
from setuptools import setup
setup(
    name='eee_pkg',
    version='1.0',
    package_dir={'': 'src'},
    packages=['eee_pkg'],
    entry_points={'console_scripts': ['eee = eee_pkg:main']},
)
""")
        self.write('buildout.cfg', """
[buildout]
develop = eee_pkg
parts = eee

[eee]
recipe = zc.recipe.egg
eggs = eee_pkg
""")
        self.system(os.path.join('bin', 'buildout'))

        with open(os.path.join('develop-eggs', 'eee_pkg.egg-link')) as f:
            self.assertEqual(
                f.read().splitlines(),
                [os.path.realpath(os.path.join('eee_pkg', 'src')), '..'])
        self.assertIn('Hello from eee_pkg',
                      self.system(os.path.join('bin', 'eee')))

    def test_develop_setuptools_dotted_name(self):
        """The .egg-info of a project with a dotted name counts as current.

        The .egg-info is named 'aaa.pkg', the built .dist-info 'aaa_pkg'.
        """
        self.mkdir('aaa.pkg')
        self.mkdir('aaa.pkg', 'aaapkg')
        self.write('aaa.pkg', 'aaapkg', '__init__.py', '')
        self.write('aaa.pkg', 'setup.py', """
from setuptools import setup
setup(name='aaa.pkg', version='1.0', packages=['aaapkg'])
""")
        self.write('buildout.cfg', """
[buildout]
develop = aaa.pkg
parts =
""")
        self.system(os.path.join('bin', 'buildout'))

        dist_infos = [d for d in os.listdir('develop-eggs')
                      if d.endswith('.dist-info')]
        self.assertEqual(dist_infos, [])


if __name__ == '__main__':
    unittest.main()
