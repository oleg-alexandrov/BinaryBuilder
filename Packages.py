#!/usr/bin/env python

from __future__ import print_function
import os, shutil
import os.path as P
import re, sys
from glob import glob
import subprocess
from BinaryBuilder import CMakePackage, GITPackage, Package, stage, warn, \
     PackageError, HelperError, SVNPackage, \
     replace_line_in_file, run, get, program_paths, get_platform, find_file, get_cores
from BinaryDist import lib_ext, which

class stereopipeline(GITPackage, CMakePackage):
    src     = 'https://github.com/NeoGeographyToolkit/StereoPipeline.git'
    def configure(self):

        asp_deps_dir = self.env['ASP_DEPS_DIR']
        boost_dir = P.join(asp_deps_dir,'include')

        if self.arch.os == 'osx':
            self.env['LDFLAGS'] = '-Wl,-headerpad_max_install_names'
        else:
            # --allow-shlib-undefined: conda ISIS doesn't export all symbols
            # ASP references (e.g. Isis::FileName::expanded). The tarball
            # resolves them at runtime via LD_LIBRARY_PATH. -lfmt needed for
            # spdlog/usgscsm header compatibility.
            self.env['LDFLAGS'] += ' -Wl,-O1 -Wl,--enable-new-dtags -Wl,--hash-style=both -m64 -Wl,--allow-shlib-undefined -lfmt -lm'

        installdir = self.env['INSTALL_DIR']
        super(stereopipeline, self).configure(other=[
            '-DASP_DEPS_DIR=' + asp_deps_dir,
            '-DVISIONWORKBENCH_INSTALL_DIR=' + installdir,
            '-DCMAKE_VERBOSE_MAKEFILE=ON',
            ])

    @stage
    def compile(self):
        super(stereopipeline, self).compile()
        # Run unit tests. If the ISIS env vars are not set,
        # the ISIS-related tests will be skipped.
        # Make install must happen before 'make check',
        # otherwise the old installed library is linked.
        #cmd = ('make', 'install')
        #self.helper(*cmd)
        super(stereopipeline, self).install()

        if self.fast or int(self.env['SKIP_TESTS']) == 1:
            print("Skipping tests.")
        else:
            cmd = ('make', 'gtest_all')
            # TODO(oalexan1): Replace buildDir below with self.builddir?
            buildDir = os.path.join(self.workdir, 'build_binarybuilder')
            self.helper(*cmd, cwd=buildDir)

    @stage
    def install(self):
        pass # We installed during the compile step so skip this.

class visionworkbench(GITPackage, CMakePackage):
    src = 'https://github.com/visionworkbench/visionworkbench.git'

    def __init__(self,env):
        super(visionworkbench,self).__init__(env)

    @stage
    def configure(self):
        ## Skip config in fast mode if config file exists
        #config_file  = P.join(self.workdir, 'config.options')
        #if self.fast and os.path.isfile(config_file): return

        #self.helper('./autogen')

        asp_deps_dir = self.env['ASP_DEPS_DIR']

        # TODO: Just remove the bad arguments!
        if self.arch.os == 'osx':
            self.env['LDFLAGS'] = '-Wl,-headerpad_max_install_names'
        else:
            self.env['LDFLAGS'] += ' -Wl,-O1 -Wl,--enable-new-dtags -Wl,--hash-style=both -m64'

        arch         = self.arch
        installdir   = self.env['INSTALL_DIR']
        super(visionworkbench, self).configure(other=[
            '-DASP_DEPS_DIR=' + asp_deps_dir,
            '-DCMAKE_VERBOSE_MAKEFILE=ON',
            # -DVW_ENABLE_SSE=0 #  on pfe
            ])

    @stage
    def compile(self):
        super(visionworkbench, self).compile()
        # Run unit tests
        # Make install must happen before 'make check',
        # otherwise the old installed library is linked.
        #cmd = ('make', 'install')
        #self.helper(*cmd)
        super(visionworkbench, self).install()

        if self.fast or int(self.env['SKIP_TESTS']) == 1:
            print("Skipping tests.")
        else:
            cmd = ('make', 'gtest_all')
            buildDir = os.path.join(self.workdir, 'build_binarybuilder')
            self.helper(*cmd, cwd=buildDir)

    @stage
    def install(self):
        pass # We installed during the compile step so skip this.

# We would like to fetch this very source code. This is used
# in the nightly builds and regressions.
class binarybuilder(GITPackage):
    src     = 'https://github.com/NeoGeographyToolkit/BinaryBuilder.git'
    def configure(self): pass

    @stage
    def compile(self, cwd=None): pass

    @stage
    def install(self): pass
