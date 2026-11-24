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

/** 执行流 / 日志流:任务队列、运行信息、步骤、工具以及规划加载提示。 */
export const ZH_STREAM: MessageDict = {
  // 规划加载提示(规划下一步时轮播)。
  'stream.planning.nextStep': '正在规划下一步…',
  'stream.planning.coordinates': '正在分析屏幕坐标…',
  'stream.planning.neural': '正在咨询神经网络…',
  'stream.planning.tacticalPlan': '正在制定战术行动计划…',
  'stream.planning.decodeUi': '正在解读界面状态与元素…',
  'stream.planning.pathways': '正在梳理决策路径…',
  'stream.planning.calibrate': '正在校准下一步动作…',
  'stream.planning.vectors': '正在对齐逻辑向量…',
  'stream.planning.subgoals': '正在评估最优子目标…',
  'stream.planning.sensory': '正在采集感知输入…',
  'stream.planning.interaction': '正在计算下一次交互…',
  'stream.planning.strategy': '正在优化执行策略…',
  'stream.planning.outcomes': '正在推演可能的结果…',
  'stream.planning.intuition': '正在调用 AI 直觉…',
  'stream.planning.command': '正在酝酿下一条指令…',
  'stream.planning.moves': '正在谋划战术走位…',

  // 任务队列下拉。
  'stream.queue.title': '任务队列',
  'stream.queue.active': '进行中的队列（{count}）',
  'stream.queue.empty': '暂无进行中或排队的任务',
  'stream.queue.history': '历史运行记录（{count}）',
  'stream.queue.emptyHistory': '暂无历史任务记录',

  // 任务卡片。
  'stream.task.device': '设备：{device}',
  'stream.task.stop': '停止此任务',
  'stream.task.delete': '删除此任务',
  'stream.task.deleteConfirm': '确定要删除这个任务吗？此操作无法撤销。',
  'stream.task.untitled': '未命名任务',
  'stream.task.id': 'ID：{id}',

  // 笔记与计划下拉。
  'stream.notes.title': '笔记与计划',
  'stream.notes.empty': '此会话暂无笔记。',

  // 模型标签与运行信息浮层。
  'stream.model.architecture': '架构：',
  'stream.model.arch.tooltip': '智能体架构：{arch}',
  'stream.model.arch.tooltipWithLlm': '智能体架构：{arch} · 模型：{llm}（{provider}）',
  'stream.model.arch.pro': 'ARTEMIS Pro（多智能体认知状态图）',
  'stream.model.arch.flash': 'ARTEMIS Flash（响应式快速循环）',
  'stream.runInfo.title': '运行信息',
  'stream.runInfo.elapsed': '已用时',
  'stream.runInfo.tokens': 'Token 用量',
  'stream.runInfo.tokensBreakdown': '输入 {input} · 输出 {output}',
  'stream.runInfo.context': '上下文',
  'stream.runInfo.ofTotal': '共 {total}',
  'stream.runInfo.resultCheck': '结果校验',
  'stream.runInfo.screenReading': '屏幕读取',
  'stream.runInfo.noFlashSettings': 'Flash 没有额外设置。',
  'stream.runInfo.tuning.verify.off': '关闭',
  'stream.runInfo.tuning.verify.final': '末尾校验',
  'stream.runInfo.tuning.verify.checkpoints': '每步校验',
  'stream.runInfo.tuning.verify.strict': '严格',
  'stream.runInfo.tuning.explore.flash': '快速浏览',
  'stream.runInfo.tuning.explore.pro': '二次查看',
  'stream.runInfo.tuning.explore.ultra': '局部放大',

  // 屏幕录制按钮。
  'stream.recording.recording': '录制中...',
  'stream.recording.preparing': '准备中...',
  'stream.recording.play': '播放录像',
  'stream.recording.stepReplay': '步骤回放',
  'stream.recording.failed': '录制失败',
  'stream.recording.label': '屏幕录制',
  'stream.recording.title.running': '任务正在运行（正在录制屏幕）',
  'stream.recording.title.preparing': '正在准备屏幕录制...',
  'stream.recording.title.play': '播放屏幕录制视频',
  'stream.recording.title.stepFailed': '录像失败——点击可逐步回放截图',
  'stream.recording.title.steps': '逐步回放截图',
  'stream.recording.title.failed': '屏幕录制生成失败',
  'stream.recording.title.default': '屏幕录制',

  // 空状态 / 加载状态。
  'stream.loading.history': '正在加载运行历史...',
  'stream.empty.title': '未选择执行流',
  'stream.empty.hint': '请在右侧任务列表中选择一个会话，查看其实时日志内容。',

  // 启动进度。
  'stream.startup.progress': '任务启动进度',
  'stream.startup.waiting': '等待 {elapsed}',
  'stream.startup.waited': '已等待 {elapsed}',
  'stream.startup.deviceReady': 'Android 设备已连接',
  'stream.startup.hierarchyReady': 'UI 层级服务已就绪',
  'stream.startup.environmentReady': '设备环境已就绪',
  'stream.startup.submitting': '正在提交任务',

  // 阶段标题。
  'stream.phase.workedFor': '耗时 {seconds} 秒',
  'stream.phase.checkedFor': '校验耗时 {seconds} 秒',

  // 流内容标签。
  'stream.label.thought': '思考',
  'stream.label.work': '执行',
  'stream.label.finding': '发现',

  // 任务报告卡片。
  'stream.report.failed': '任务执行失败',
  'stream.report.completed': '任务已完成',
  'stream.report.summary': '摘要：',
  'stream.report.findings': '报告与结论',
  'stream.report.finalState': '最终验证状态',
  'stream.report.postVerification': '验证后',
  'stream.report.taskReport': '任务报告',
  'stream.report.viewInNotes': '在笔记中查看',

  // 任务状态。
  'stream.status.idle': '空闲',
  'stream.status.running': '运行中',
  'stream.status.paused': '已暂停',
  'stream.status.pending': '待处理',
  'stream.status.completed': '已完成',
  'stream.status.failed': '失败',
  'stream.status.cancelled': '已取消',
  'stream.status.offline': '离线',

  // 操作 / 工具详情标签。
  'stream.action.target': '目标',
  'stream.action.coordinates': '坐标',
  'stream.action.bounds': '目标边界',
  'stream.action.class': '目标类',
  'stream.action.label': '操作',
  'stream.action.pre': '操作前',
  'stream.action.post': '操作后',
  'stream.action.command': '命令',
  'stream.action.cwd': '工作目录',
  'stream.action.cwdShort': '工作目录',
  'stream.action.terminalId': '终端 ID',
  'stream.action.analysis': '分析',
  'stream.action.details': '详情',
  'stream.action.inputLabel.input': '输入',
  'stream.action.inputLabel.inputText': '输入文本',
  'stream.action.inputLabel.duration': '时长',
  'stream.action.inputLabel.direction': '方向',
  'stream.action.inputLabel.key': '按键',

  // LLM 重试 / 失败提示。
  'stream.llm.temporarilyUnavailable': 'LLM 暂时不可用',
  'stream.llm.retryingIn': '{delay} 后重试…',
  'stream.llm.retryGuidance': '频繁重试通常意味着 API 速率限制偏低。可考虑提高限额或降低并发请求数。',
  'stream.llm.retrying': '正在重试 LLM 请求 · 已等待 {waited}',
  'stream.llm.requestFailed': 'LLM 请求失败',
  'stream.llm.whatHappened': '发生了什么：',
  'stream.llm.whatHappenedDetail': '自动重试之后，AI 请求仍未能完成。',
  'stream.llm.failureReason': '失败原因：',
  'stream.llm.waited': '已等待：',
  'stream.llm.retryDetails': '重试详情',
  'stream.llm.retryN': '第 {n} 次重试',
  'stream.llm.planned': '计划 {delay}',
  'stream.llm.waitedDuration': '已等待 {duration}',
  'stream.llm.noDetails': '请求失败后，AI 服务商未返回错误详情。',
  'stream.llm.continueTask': '继续任务',
  'stream.llm.continueTitle': '继续已暂停的任务',
  'stream.llm.pausedHint': '任务已暂停 · 当前没有步骤在运行',
  'stream.llm.resetDefault': '输出生成时发生请求错误，通常由 API 优先级较低导致。',
  'stream.llm.resetDefaultWaiting': '输出生成时发生请求错误，通常由 API 优先级较低导致。正在自动重试…',

  // 视频分析工具。
  'stream.video.analyzing': '正在分析屏幕录像',
  'stream.video.label': '屏幕录像',
  'stream.video.segmentsSaved': '已保存 {done}/{total} 个片段',
  'stream.video.openAt': '在 {range} 处打开录像',

  // 层级来源切换提示。
  'stream.backend.switched': 'UI 层级来源已更改',

  // 通用工具。
  'stream.tool.fallback': '工具',
  'stream.tool.viewNoteContent': '点击查看笔记内容',

  // 校验(verifier)通道。
  'stream.check.phase.final': '最终校验',
  'stream.check.phase.outcome': '结果',
  'stream.check.phase.default': '校验',
  'stream.check.method.assert': '测试断言',
  'stream.check.method.mustPass': '必须通过',
  'stream.check.method.atEnd': '末尾校验',
  'stream.check.verdict.passed': '通过',
  'stream.check.verdict.failed': '未通过',
  'stream.check.verdict.inconclusive': '无法确认',
  'stream.check.verdict.superseded': '已被更新的校验取代',
  'stream.check.verdict.unchecked': '未校验',
  'stream.check.note.notFinished': '尚未完成：{text}',
  'stream.check.note.reverted': '该步骤已被退回重做。',
  'stream.check.status.goalCompleted': '目标已完成',
  'stream.check.status.blocked': '受阻',
  'stream.check.status.partiallyCompleted': '部分完成',
  'stream.check.status.checking': '校验中…',
  'stream.check.status.superseded': '已被取代',
  'stream.check.status.notChecked': '未校验',
  'stream.check.status.noVerdict': '无结论',
  'stream.check.status.failedCount': '{count} 项未通过',
  'stream.check.status.inconclusive': '结论不明',
  'stream.check.status.passed': '通过',
  'stream.check.status.done': '已完成',
  'stream.check.counts.passed': '项通过',
  'stream.check.counts.failed': '项未通过',
  'stream.check.counts.inconclusive': '项结论不明',
  'stream.check.counts.notChecked': '项未校验',
  'stream.check.tag.verify': '校验',
  'stream.check.atEnd': '末尾',

  // Token 提示。
  'stream.token.tooltip': '已消耗 {tokens} tokens',
  'stream.token.tooltipSplit': '已消耗 {tokens} tokens（输入 {input} / 输出 {output}）',

  // 图片弹窗。
  'stream.image.closePreview': '关闭图片预览',

  // 图片替代文本。
  'stream.alt.finalScreenshot': '最终屏幕截图',
  'stream.alt.postScreenshot': '操作后截图',
  'stream.alt.preActionScreenshot': '操作前截图',
  'stream.alt.postActionScreenshot': '操作后截图',
  'stream.alt.zoomedScreenshot': '放大截图',

  // 旧版执行流卡片视图。
  'stream.legacy.title': '👣 实时执行流（旧版卡片视图）',
  'stream.legacy.subtitle': '选择一个会话，监控智能体的原始活动',
  'stream.legacy.activeSession': '当前会话：',
  'stream.legacy.selectSession': '-- 请选择会话 --',
  'stream.legacy.unnamedGoal': '未命名目标',
  'stream.legacy.emptyHint': '请从上方下拉框中选择一个正在运行的会话，查看实时日志内容。',
  'stream.legacy.summaryLabel': '💬 发给用户的消息 / 摘要：',
  'stream.legacy.thinkingLabel': '🧠 模型思考过程（点击展开）',
  'stream.legacy.planLabel': '📝 原始计划 / 思考（点击展开）',
  'stream.legacy.toolDetails': '🛠️ 工具调用详情（点击展开）',
  'stream.legacy.execResult': '✓ 执行结果（点击展开）',
  'stream.legacy.rawPayload': '📄 原始负载数据（点击展开）'
};
