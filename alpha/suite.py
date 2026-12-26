# suite.py LABEL: Kivy's own picture test set (kivy/tools/image-testsuite) with the loader
import os
import sys

os.environ['KIVY_LOG_MODE'] = 'PYTHON'
import kivy.tests.test_imageloader as t

cls = {x.__name__: x for x in t.ImageLoader.loaders}['ImageLoader' + (sys.argv[2] if len(sys.argv) > 2 else 'ImageIO')]
case = t.ImageLoaderTestCase('test_missing_tests')
case.setUp()
case.fail = lambda msg: print('SUITE', sys.argv[1], msg)
ctx = case._test_imageloader(cls)
ok, skip, fail, stats = ctx.results
print('SUITE', sys.argv[1], 'passed', ok, 'skipped', skip, 'failed', fail)
keys = sorted({k for s in stats.values() for k in s if k.startswith('testname+ext:')})
for k in keys:
    print('SUITE', sys.argv[1], '%-28s ok %5d  skip %4d  fail %4d' % (
        k.split(':')[1], *(stats.get(s, {}).get(k, 0) for s in ('ok', 'skip', 'fail'))))
