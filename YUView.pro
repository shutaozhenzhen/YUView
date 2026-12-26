TEMPLATE = subdirs

# Translation sources (run lupdate/lrelease, see tools/i18n)
TRANSLATIONS += translations/yuview_zh_CN.ts
SUBDIRS = YUViewLib YUViewApp

YUViewApp.subdir = YUViewApp
YUViewLib.subdir = YUViewLib

YUViewApp.depends = YUViewLib

UNITTESTS {
  SUBDIRS += Googletest
  Googletest.subdir = submodules/googletest-qmake
  
  SUBDIRS += YUViewUnitTest
  YUViewUnitTest.subdir = YUViewUnitTest
  YUViewUnitTest.depends = Googletest
  YUViewUnitTest.depends = YUViewLib
}
