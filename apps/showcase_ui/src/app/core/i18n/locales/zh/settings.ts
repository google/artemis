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

/** Console preferences surfaced inside the System Setup guide. */
export const ZH_SETTINGS: MessageDict = {
  'settings.prefs.title': '界面与运行偏好',
  'settings.prefs.desc': '这些选项会保存到服务端数据库，下次打开控制台依然生效。',
  'settings.prefs.language': '界面语言',
  'settings.prefs.languageHint': '切换控制台的中英文显示。',
  'settings.prefs.langZh': '中文',
  'settings.prefs.langEn': 'English',
  'settings.prefs.screenOff': '运行任务时关闭手机屏幕',
  'settings.prefs.screenOffHint': '通过 scrcpy 关闭物理屏幕，设备保持唤醒，识屏与点击不受影响。',
  'settings.prefs.unlockPin': '锁屏密码',
  'settings.prefs.unlockPinHint': '填写后，任务在锁屏状态下会自动唤醒并输入密码解锁；留空则直接报错不执行。密码保存在本地数据库。',
  'settings.prefs.unlockTest': '测试解锁',
  'settings.prefs.unlockOk': '解锁成功',
  'settings.prefs.unlockAlreadyOpen': '设备未锁屏',
  'settings.prefs.unlockFailed': '解锁失败，请检查密码是否为数字 PIN',
  'settings.prefs.saving': '保存中…',
  'settings.prefs.saved': '已保存',
  'settings.prefs.saveError': '保存失败'
};
