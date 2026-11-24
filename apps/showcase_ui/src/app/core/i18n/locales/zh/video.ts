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

/** Floating video player: live screen stream, video playback and step replay. */
export const ZH_VIDEO: MessageDict = {
  'video.header.live': '实时设备画面',
  'video.header.stepReplay': '分步回放（{progress}）',
  'video.header.preparing': '正在准备录像',
  'video.header.screenRecording': '屏幕录制',
  'video.header.minimize': '最小化',
  'video.header.restore': '还原',
  'video.header.theaterMode': '影院模式',
  'video.header.exitTheater': '退出影院模式',
  'video.header.theaterAria': '影院模式',
  'video.mode.video.label': '视频',
  'video.mode.video.title': '视频录像',
  'video.mode.steps.label': '分步',
  'video.mode.steps.title': '分步截图回放',
  'video.live.badge': '直播',
  'video.live.refresh': '刷新实时画面',
  'video.live.connecting.title': '设备画面连接中',
  'video.live.connecting.desc': '正在等待 ADB 设备画面串流…',
  'video.live.reconnect': '重新连接',
  'video.loading.preparing': '正在准备屏幕录像…',
  'video.loading.loading': '正在加载屏幕录像…',
  'video.loading.finalizing': '正在生成屏幕录像…',
  'video.step.notice': '无法使用屏幕录像，改为逐步回放截图。',
  'video.step.loading': '正在加载截图…',
  'video.step.error': '该步骤暂无截图预览',
  'video.step.badge': '步骤 {number}',
  'video.step.pre.label': '操作前',
  'video.step.post.label': '操作后',
  'video.step.pre.title': '查看操作前的画面（含触控坐标）',
  'video.step.post.title': '查看操作执行后的画面',
  'video.step.pin': '固定详情卡片（始终显示）',
  'video.step.unpin': '取消固定详情卡片（鼠标移开时自动隐藏）',
  'video.step.tick': '步骤 {number}：{title}',
  'video.step.counter': '步骤 {current} / {total}',
  'video.step.openImage': '在新标签页打开截图',
  'video.step.clickHint': '点击在新标签页查看图片',
  'video.ctrl.play': '播放',
  'video.ctrl.pause': '暂停',
  'video.ctrl.playSlideshow': '播放幻灯片',
  'video.ctrl.prevStep': '上一步',
  'video.ctrl.nextStep': '下一步',
  'video.ctrl.replay': '从头重播',
  'video.ctrl.speedTitle': '倍速：{rate}x（点击循环切换）',
  'video.ctrl.loopOn': '循环播放已开启',
  'video.ctrl.loopOff': '开启循环播放',
  'video.ctrl.mute': '静音',
  'video.ctrl.unmute': '取消静音',
  'video.ctrl.openVideo': '在新标签页打开视频',
  'video.empty.failedTitle': '录像回放失败',
  'video.empty.noVideoTitle': '暂无可用录像',
  'video.empty.failedDesc': '已完成的录像无法播放。',
  'video.empty.noVideoDesc': '未找到该任务的屏幕录像。',
  'video.empty.finalizeFailed': '屏幕录像生成失败。',
  'video.empty.loadFailed': '无法加载屏幕录像。',
  'video.empty.timedOut': '屏幕录像生成超时，可重试。'
};
