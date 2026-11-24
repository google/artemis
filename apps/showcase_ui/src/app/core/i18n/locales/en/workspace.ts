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

/** Workspace page: floating command dock, task submission and agent profile toggle. */
export const EN_WORKSPACE: MessageDict = {
  'workspace.dock.placeholder.dormant': 'Start a new task...',
  'workspace.dock.placeholder.flash': 'Flash: fast single-look loop for everyday app tasks',
  'workspace.dock.placeholder.pro': 'Pro: plans first, checks results and recovers from blocked steps. For long or complex tasks',
  'workspace.dock.clear': 'Clear input text',
  'workspace.dock.start.aria': 'Start task',
  'workspace.dock.start.busy': 'Starting task...',
  'workspace.dock.start.title': 'Start task (Enter)',
  'workspace.dock.stop.titleFallback': 'Stop current running task',
  'workspace.dock.stop.titleGoal': 'Stop current task: "{goal}"',
  'workspace.dock.stop.titleId': 'Stop current task ({id})',
  'workspace.profile.aria': 'Select Agent Architecture',
  'workspace.profile.flash.title': 'Flash: fast single-look loop for everyday app tasks (3–5s/step)',
  'workspace.profile.pro.title': 'Pro: plans first, checks results and recovers from blocked steps. For long or complex tasks (15–40s/step)',
  'workspace.error.close': 'Close error message',
  'workspace.error.runnerBusy': 'The runner is busy. Please wait for current task to finish.'
};
