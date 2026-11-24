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

import { EN_COMMON } from './common';
import { EN_NAV } from './nav';
import { EN_HOME } from './home';
import { EN_STREAM } from './stream';
import { EN_WORKSPACE } from './workspace';
import { EN_CHAT } from './chat';
import { EN_VIDEO } from './video';
import { EN_TASKS } from './tasks';
import { EN_SETTINGS } from './settings';
import { EN_AUTOMATIONS } from './automations';
import { EN_NOTIFICATIONS } from './notifications';

/**
 * English dictionary (source of truth for the original wording).
 *
 * New modules: create `./en/<module>.ts` exporting a `MessageDict`,
 * then spread it here. Keys must stay identical across locales.
 */
export const EN: MessageDict = {
  ...EN_COMMON,
  ...EN_NAV,
  ...EN_HOME,
  ...EN_STREAM,
  ...EN_WORKSPACE,
  ...EN_CHAT,
  ...EN_VIDEO,
  ...EN_TASKS,
  ...EN_SETTINGS,
  ...EN_AUTOMATIONS,
  ...EN_NOTIFICATIONS
};
