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
export const ZH_CHAT: MessageDict = {
  'chat.tab.tasks': '任务队列',
  'chat.tab.notes': '笔记与计划',
  'chat.header.clearHistory': '清空所有任务和历史记录',
  'chat.queue.section': '进行中的队列（{count}）',
  'chat.queue.empty': '暂无进行中或排队中的任务。',
  'chat.history.section': '历史运行记录（{count}）',
  'chat.history.empty': '暂无历史任务。',
  'chat.task.device': '设备：{serial}',
  'chat.task.stop': '停止此任务',
  'chat.task.delete': '删除此任务',
  'chat.task.unnamed': '未命名任务',
  'chat.task.id': 'ID：{id}',
  'chat.status.running': '运行中',
  'chat.status.paused': '已暂停',
  'chat.status.completed': '已完成',
  'chat.status.pending': '待处理',
  'chat.status.failed': '失败',
  'chat.status.cancelled': '已取消',
  'chat.notes.empty.title': '暂无笔记与计划',
  'chat.notes.empty.subtitle': '本次会话没有记录任何笔记或结构化计划。',
  'chat.confirm.clearHistory': '确定清空所有任务和历史记录吗？此操作无法撤销。',
  'chat.confirm.deleteTask': '确定删除此任务吗？此操作无法撤销。',
  'chat.error.runnerBusy': '运行器正忙，请等待当前任务结束。',
  'chat.error.clearHistory': '清空历史记录失败。',
  'chat.error.deleteTask': '删除任务失败。'
};
