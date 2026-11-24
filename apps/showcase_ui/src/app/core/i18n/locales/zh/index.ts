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

import { ZH_COMMON } from './common';
import { ZH_NAV } from './nav';
import { ZH_HOME } from './home';
import { ZH_STREAM } from './stream';
import { ZH_WORKSPACE } from './workspace';
import { ZH_CHAT } from './chat';
import { ZH_VIDEO } from './video';
import { ZH_TASKS } from './tasks';
import { ZH_SETTINGS } from './settings';
import { ZH_AUTOMATIONS } from './automations';
import { ZH_NOTIFICATIONS } from './notifications';

/**
 * Chinese dictionary.
 *
 * New modules: create `./zh/<module>.ts` exporting a `MessageDict`,
 * then spread it here. Keys must stay identical across locales.
 */
export const ZH: MessageDict = {
  ...ZH_COMMON,
  ...ZH_NAV,
  ...ZH_HOME,
  ...ZH_STREAM,
  ...ZH_WORKSPACE,
  ...ZH_CHAT,
  ...ZH_VIDEO,
  ...ZH_TASKS,
  ...ZH_SETTINGS,
  ...ZH_AUTOMATIONS,
  ...ZH_NOTIFICATIONS
};
