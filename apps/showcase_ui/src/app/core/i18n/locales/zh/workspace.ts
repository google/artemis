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
export const ZH_WORKSPACE: MessageDict = {
  'workspace.dock.placeholder.dormant': '开始新任务…',
  'workspace.dock.placeholder.flash': 'Flash：单轮快速循环，适合日常应用任务',
  'workspace.dock.placeholder.pro': 'Pro：先规划，再核对结果，并能从阻塞中恢复，适合长任务或复杂任务',
  'workspace.dock.clear': '清空输入内容',
  'workspace.dock.start.aria': '开始任务',
  'workspace.dock.start.busy': '正在启动任务…',
  'workspace.dock.start.title': '开始任务（回车）',
  'workspace.dock.stop.titleFallback': '停止当前运行的任务',
  'workspace.dock.stop.titleGoal': '停止当前任务："{goal}"',
  'workspace.dock.stop.titleId': '停止当前任务（{id}）',
  'workspace.profile.aria': '选择智能体架构',
  'workspace.profile.flash.title': 'Flash：单轮快速循环，适合日常应用任务（每步 3–5 秒）',
  'workspace.profile.pro.title': 'Pro：先规划，再核对结果，并能从阻塞中恢复，适合长任务或复杂任务（每步 15–40 秒）',
  'workspace.error.close': '关闭错误提示',
  'workspace.error.runnerBusy': '运行器正忙，请等待当前任务结束。'
};
