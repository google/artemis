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

/** Chat interface sidebar: task queue, history, status badges and notes tab. */
export const EN_CHAT: MessageDict = {
  'chat.tab.tasks': 'Task Queue',
  'chat.tab.notes': 'Notes & Plans',
  'chat.header.clearHistory': 'Clear all tasks and history',
  'chat.queue.section': 'Active Queue ({count})',
  'chat.queue.empty': 'No active or queued tasks.',
  'chat.history.section': 'Past Runs & History ({count})',
  'chat.history.empty': 'No past tasks.',
  'chat.task.device': 'Device: {serial}',
  'chat.task.stop': 'Stop this task',
  'chat.task.delete': 'Delete this task',
  'chat.task.unnamed': 'Unnamed Task',
  'chat.task.id': 'ID: {id}',
  'chat.status.running': 'Running',
  'chat.status.paused': 'Paused',
  'chat.status.completed': 'Completed',
  'chat.status.pending': 'Pending',
  'chat.status.failed': 'Failed',
  'chat.status.cancelled': 'Cancelled',
  'chat.notes.empty.title': 'No Notes & Plans',
  'chat.notes.empty.subtitle': 'No notes or structured plans were recorded for this session.',
  'chat.confirm.clearHistory': 'Are you sure you want to clear all tasks and history? This cannot be undone.',
  'chat.confirm.deleteTask': 'Are you sure you want to delete this task? This cannot be undone.',
  'chat.error.runnerBusy': 'The runner is busy. Please wait for the current task to finish.',
  'chat.error.clearHistory': 'Failed to clear history.',
  'chat.error.deleteTask': 'Failed to delete task.'
};
