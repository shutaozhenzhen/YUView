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

#pragma once

#include <QCoreApplication>
#include <QString>
#include <QStringList>

/* Generic runtime translation handling for YUView.
 *
 * Translations are Qt .qm files called "yuview_<language>.qm" (e.g. "yuview_zh_CN.qm"). They are
 * looked up in the following places (first hit wins):
 *   - <application dir>/translations
 *   - <application dir>
 *   - Qt resource ":/translations"
 *
 * The language is chosen in this order:
 *   1. environment variable YUVIEW_LANG (e.g. "zh_CN", "en", "system")
 *   2. the "General/language" setting (Settings -> UI -> Language)
 *   3. the system locale
 *
 * Adding a new language requires no code changes: add a <language>.ts file to translations/,
 * run lupdate/lrelease (see tools/i18n) and drop the resulting .qm next to the executable (or into
 * the resource file).
 */
namespace translations {

/** Registers the embedded translation resources. Must be called before the resources
 *  (":/translations/...") can be accessed. installTranslators() calls this automatically. */
void initResources();

/** All available language codes, e.g. {"en", "zh_CN"}. "en" is the source language. */
QStringList availableLanguages();

/** Human readable name of a language code (e.g. "中文" for "zh_CN"). */
QString languageDisplayName(const QString &languageCode);

/** The language the user configured. Empty means "system default". */
QString configuredLanguage();

/** The language that should be used (environment, configured value or system locale). */
QString resolveLanguage();

/** Install the translators for YUView and Qt for resolveLanguage().
 *  Call this directly after creating the QCoreApplication instance and before creating the UI. */
void installTranslators(QCoreApplication &app);

} // namespace translations
