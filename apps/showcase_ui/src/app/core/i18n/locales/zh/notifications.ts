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
export const ZH_NOTIFICATIONS: MessageDict = {
  'notifications.title': '消息流',
  'notifications.subtitle': '手机通知栏里出现过的所有消息，用于排查和建立自动化规则。',
  'notifications.refresh': '刷新',
  'notifications.clear': '清空',
  'notifications.confirmClear': '确定清空全部消息记录吗？此操作不可恢复。',
  'notifications.cleared': '已清空 {count} 条消息记录',
  'notifications.loading': '加载中…',
  'notifications.empty': '还没有采集到任何通知。',
  'notifications.emptyHint': '通知只在手机收到消息且产生通知时才会出现；应用内前台收到消息通常不产生通知。',
  'notifications.error.load': '加载消息流失败。',
  'notifications.col.time': '时间',
  'notifications.col.app': '应用',
  'notifications.col.content': '内容',
  'notifications.col.state': '状态',
  'notifications.filter.all': '全部状态',
  'notifications.filter.allApps': '全部应用',
  'notifications.filter.allRules': '全部规则',
  'notifications.view.session': '按会话',
  'notifications.view.app': '按应用',
  'notifications.view.rule': '按规则',
  'notifications.view.time': '按日期',
  'notifications.group.count': '{count} 条',
  'notifications.unmatchedRule': '未匹配任何规则',
  'notifications.noTitle': '（无会话名）',
  'notifications.state.pending': '待处理',
  'notifications.state.dispatched': '已触发',
  'notifications.state.baseline': '历史基线',
  'notifications.state.expired': '已过期',
  'notifications.groupSummary': '分组汇总（不含具体内容）',
  'notifications.packageUnknown': '未知应用'
};
