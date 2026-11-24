/**
 * Copyright 2026 Google LLC
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

import { MessageDict } from '../../i18n.types';

/** Console preferences surfaced inside the System Setup guide. */
export const EN_SETTINGS: MessageDict = {
  'settings.prefs.title': 'Interface & Runtime Preferences',
  'settings.prefs.desc': 'These options are stored in the server database and persist across sessions.',
  'settings.prefs.language': 'Interface language',
  'settings.prefs.languageHint': 'Switch the console between Chinese and English.',
  'settings.prefs.langZh': '中文',
  'settings.prefs.langEn': 'English',
  'settings.prefs.screenOff': 'Turn the phone screen off while running tasks',
  'settings.prefs.screenOffHint': 'Uses scrcpy to power off the physical screen while keeping the device awake; capture and taps are unaffected.',
  'settings.prefs.unlockPin': 'Lock-screen PIN',
  'settings.prefs.unlockPinHint': 'When set, a locked device is woken up and unlocked with this PIN before a task runs; leave it empty to abort instead. Stored in the local database.',
  'settings.prefs.unlockTest': 'Test unlock',
  'settings.prefs.unlockOk': 'Unlocked successfully',
  'settings.prefs.unlockAlreadyOpen': 'Device is not locked',
  'settings.prefs.unlockFailed': 'Unlock failed; check that the PIN is numeric',
  'settings.prefs.saving': 'Saving…',
  'settings.prefs.saved': 'Saved',
  'settings.prefs.saveError': 'Save failed'
};
