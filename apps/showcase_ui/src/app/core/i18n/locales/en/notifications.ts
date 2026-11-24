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

/** Message feed: the captured notification stream from the device. */
export const EN_NOTIFICATIONS: MessageDict = {
  'notifications.title': 'Message feed',
  'notifications.subtitle': 'Every message that appeared in the phone notification shade, for debugging and building automations.',
  'notifications.refresh': 'Refresh',
  'notifications.clear': 'Clear',
  'notifications.confirmClear': 'Clear the entire message history? This cannot be undone.',
  'notifications.cleared': 'Cleared {count} records',
  'notifications.loading': 'Loading…',
  'notifications.empty': 'No notification captured yet.',
  'notifications.emptyHint': 'Notifications only appear when the phone posts one; messages received while the app is in the foreground usually do not post a notification.',
  'notifications.error.load': 'Failed to load the message feed.',
  'notifications.col.time': 'Time',
  'notifications.col.app': 'App',
  'notifications.col.content': 'Content',
  'notifications.col.state': 'State',
  'notifications.filter.all': 'All states',
  'notifications.filter.allApps': 'All apps',
  'notifications.filter.allRules': 'All rules',
  'notifications.view.session': 'By chat',
  'notifications.view.app': 'By app',
  'notifications.view.rule': 'By rule',
  'notifications.view.time': 'By date',
  'notifications.group.count': '{count} messages',
  'notifications.unmatchedRule': 'No matching rule',
  'notifications.noTitle': '(no chat name)',
  'notifications.state.pending': 'Pending',
  'notifications.state.dispatched': 'Triggered',
  'notifications.state.baseline': 'Baseline',
  'notifications.state.expired': 'Expired',
  'notifications.groupSummary': 'Group summary (no content)',
  'notifications.packageUnknown': 'Unknown app'
};
