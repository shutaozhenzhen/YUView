/*  This file is part of YUView - The YUV player with advanced analytics toolset
*   <https://github.com/IENT/YUView>
*   Copyright (C) 2015  Institut für Nachrichtentechnik, RWTH Aachen University, GERMANY
*
*   This program is free software; you can redistribute it and/or modify
*   it under the terms of the GNU General Public License as published by
*   the Free Software Foundation; either version 3 of the License, or
*   (at your option) any later version.
*
*   In addition, as a special exception, the copyright holders give
*   permission to link the code of portions of this program with the
*   OpenSSL library under certain conditions as described in each
*   individual source file, and distribute linked combinations including
*   the two.
*
*   You must obey the GNU General Public License in all respects for all
*   of the code used other than OpenSSL. If you modify file(s) with this
*   exception, you may extend this exception to your version of the
*   file(s), but you are not obligated to do so. If you do not wish to do
*   so, delete this exception statement from your version. If you delete
*   this exception statement from all source files in the program, then
*   also delete it here.
*
*   This program is distributed in the hope that it will be useful,
*   but WITHOUT ANY WARRANTY; without even the implied warranty of
*   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
*   GNU General Public License for more details.
*
*   You should have received a copy of the GNU General Public License
*   along with this program. If not, see <http://www.gnu.org/licenses/>.
*/

#include "TranslationHelper.h"

#include <QDir>
#include <QLibraryInfo>
#include <QLocale>
#include <QSettings>
#include <QTranslator>

// The translations are compiled into the YUViewLib static library. Resources inside a static
// library are dropped by the linker unless they are explicitly initialized.
static void initTranslationResources()
{
  Q_INIT_RESOURCE(translations);
}

namespace translations {

void initResources()
{
  initTranslationResources();
}

namespace {

const char *translationFilePrefix = "yuview";
const char *languageSettingKey   = "General/language";

QStringList searchDirectories()
{
  QStringList dirs;
  dirs << QCoreApplication::applicationDirPath() + "/translations";
  dirs << QCoreApplication::applicationDirPath();
  dirs << QStringLiteral(":/translations");
  return dirs;
}

QString systemLanguage()
{
  const auto locale = QLocale::system();
  if (!locale.name().isEmpty())
    return locale.name();
  return QLocale::system().uiLanguages().value(0);
}

} // namespace

QStringList availableLanguages()
{
  QStringList languages;
  languages << QStringLiteral("en"); // the source language is always available

  const auto pattern = QString(translationFilePrefix) + "_*.qm";
  for (const auto &dir : searchDirectories())
  {
    QDir directory(dir);
    if (!directory.exists())
      continue;
    for (const auto &fileName : directory.entryList(QStringList() << pattern, QDir::Files))
    {
      auto code = fileName.mid(static_cast<int>(qstrlen(translationFilePrefix)) + 1);
      code.chop(3); // remove ".qm"
      if (!code.isEmpty() && !languages.contains(code))
        languages.append(code);
    }
  }

  languages.sort();
  return languages;
}

QString languageDisplayName(const QString &languageCode)
{
  if (languageCode.compare("en", Qt::CaseInsensitive) == 0)
    return QStringLiteral("English");

  const QLocale locale(languageCode);
  auto          name = locale.nativeLanguageName();
  if (name.isEmpty())
    name = locale.languageToString(locale.language());
  if (name.isEmpty())
    return languageCode;

  const auto country = locale.nativeCountryName();
  if (!country.isEmpty())
    name += " (" + country + ")";
  return name;
}

QString configuredLanguage()
{
  QSettings settings;
  return settings.value(languageSettingKey, "").toString();
}

QString resolveLanguage()
{
  const auto fromEnvironment = qEnvironmentVariable("YUVIEW_LANG");
  if (!fromEnvironment.isEmpty() && fromEnvironment != "system")
    return fromEnvironment;

  const auto configured = configuredLanguage();
  if (!configured.isEmpty() && configured != "system")
    return configured;

  return systemLanguage();
}

void installTranslators(QCoreApplication &app)
{
  initResources();

  const auto language = resolveLanguage();
  if (language.isEmpty())
    return;

  // Try the exact locale first (e.g. "zh_CN"), then the language only (e.g. "zh")
  QStringList candidates;
  candidates << language;
  const auto baseLanguage = language.section('_', 0, 0).section('-', 0, 0);
  if (!baseLanguage.isEmpty() && !candidates.contains(baseLanguage))
    candidates << baseLanguage;

#if QT_VERSION >= QT_VERSION_CHECK(6, 0, 0)
  const auto qtTranslationsPath = QLibraryInfo::path(QLibraryInfo::TranslationsPath);
#else
  const auto qtTranslationsPath = QLibraryInfo::location(QLibraryInfo::TranslationsPath);
#endif

  // Qt's own strings (standard dialogs, context menus, ...)
  for (const auto &candidate : candidates)
  {
    auto *qtTranslator = new QTranslator(&app);
    if (qtTranslator->load("qtbase_" + candidate, qtTranslationsPath) ||
        qtTranslator->load("qt_" + candidate, qtTranslationsPath))
      app.installTranslator(qtTranslator);
    else
      delete qtTranslator;
  }

  // No translation needed if the source language is requested
  if (baseLanguage.compare("en", Qt::CaseInsensitive) == 0)
    return;

  // YUView's own strings
  for (const auto &candidate : candidates)
  {
    for (const auto &dir : searchDirectories())
    {
      auto *translator = new QTranslator(&app);
      if (translator->load(QString(translationFilePrefix) + "_" + candidate, dir))
      {
        app.installTranslator(translator);
        return;
      }
      delete translator;
    }
  }
}

} // namespace translations
