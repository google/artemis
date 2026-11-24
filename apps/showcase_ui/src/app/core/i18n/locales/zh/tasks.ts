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

/** Recommended task library copy (display only; `goal` stays in English). */
export const ZH_TASKS: MessageDict = {
  // Task titles / descriptions / tags
  'tasks.maps_coffee.title': '找一家精品咖啡店',
  'tasks.maps_coffee.description': '在 Google 地图里搜附近好评最高的咖啡店',
  'tasks.maps_coffee.tag': '地图',

  'tasks.pro_commute_share.title': '查通勤时间并拟条短信',
  'tasks.pro_commute_share.description': '在地图里查去机场的时间，算好到达时刻，再到信息里拟一条告知短信',
  'tasks.pro_commute_share.tag': '地图 + 信息',

  'tasks.gmail_receipts.title': '翻最近的订单邮件',
  'tasks.gmail_receipts.description': '在 Gmail 里找出最近的航班或快递确认邮件',
  'tasks.gmail_receipts.tag': 'Gmail',

  'tasks.pro_email_to_calendar.title': '把邮件里的行程记进日历',
  'tasks.pro_email_to_calendar.description': '从 Gmail 邮件里提取航班或活动日期，再到日历里建对应日程',
  'tasks.pro_email_to_calendar.tag': 'Gmail + 日历',

  'tasks.chrome_research.title': '搜最新的 AI 突破',
  'tasks.chrome_research.description': '用 Chrome 搜多模态 AI 的最新进展',
  'tasks.chrome_research.tag': 'Chrome',

  'tasks.pro_research_keep.title': '做产品调研并记笔记',
  'tasks.pro_research_keep.description': '在 Chrome 里对比 3 款热门耳机，到 Keep 笔记里整理对比结果',
  'tasks.pro_research_keep.tag': 'Chrome + Keep 笔记',

  'tasks.youtube_lofi.title': '播放 Lo-Fi 音乐电台',
  'tasks.youtube_lofi.description': '在 YouTube 上搜并播放 Lo-Fi 嘻哈直播',
  'tasks.youtube_lofi.tag': 'YouTube',

  'tasks.settings_display_wifi.title': '开深色模式并查 Wi-Fi',
  'tasks.settings_display_wifi.description': '在设置里打开深色主题，并确认网络连接状态',
  'tasks.settings_display_wifi.tag': '设置',

  'tasks.pro_settings_qa.title': '逐项体检系统并排查崩溃',
  'tasks.pro_settings_qa.description': '挨个打开设置的子菜单，确认每个页面都能正常加载、没有崩溃弹窗',
  'tasks.pro_settings_qa.tag': '设置 QA',

  'tasks.clock_timer.title': '来个 25 分钟番茄钟',
  'tasks.clock_timer.description': '在时钟应用里设一个 25 分钟的专注倒计时',
  'tasks.clock_timer.tag': '时钟',

  'tasks.calc_gratuity.title': '算小费并平摊账单',
  'tasks.calc_gratuity.description': '用计算器算 186.40 美元的 18% 小费，再按 3 个人平摊',
  'tasks.calc_gratuity.tag': '计算器',

  'tasks.photos_inspect.title': '查看最新的截图',
  'tasks.photos_inspect.description': '打开 Google 相册，看最近一张截图',
  'tasks.photos_inspect.tag': '相册',

  'tasks.wechat_browse.title': '看看微信消息',
  'tasks.wechat_browse.description': '打开微信，翻看最近的几条聊天',
  'tasks.wechat_browse.tag': '微信',

  'tasks.pro_wechat_to_calendar.title': '把微信通知记进日历',
  'tasks.pro_wechat_to_calendar.description': '从微信聊天里找出最新的会议通知，提取时间和主题，再到日历里建日程',
  'tasks.pro_wechat_to_calendar.tag': '微信 + 日历',

  'tasks.xhs_coffee_guide.title': '小红书搜咖啡店攻略',
  'tasks.xhs_coffee_guide.description': '在小红书搜热门精品咖啡店测评',
  'tasks.xhs_coffee_guide.tag': '小红书',

  'tasks.meituan_ramen_search.title': '在美团找家拉面馆',
  'tasks.meituan_ramen_search.description': '在美团或大众点评上搜附近评分最高的拉面',
  'tasks.meituan_ramen_search.tag': '美团',

  'tasks.bilibili_stream.title': 'B 站看个技术视频',
  'tasks.bilibili_stream.description': '在哔哩哔哩搜「AI Agent 架构」并播放最匹配的视频',
  'tasks.bilibili_stream.tag': '哔哩哔哩',

  'tasks.pro_playstore_review.title': '逛 Play 商店做应用对比',
  'tasks.pro_playstore_review.description':
    '在 Google Play 上搜评分最高的任务管理应用，对比前两名的评分和最新评价，并记录建议',
  'tasks.pro_playstore_review.tag': 'Play 商店',

  // App display names (by package)
  'tasks.app.com.google.android.apps.maps': '地图',
  'tasks.app.com.google.android.gm': 'Gmail',
  'tasks.app.com.android.chrome': 'Chrome',
  'tasks.app.com.google.android.youtube': 'YouTube',
  'tasks.app.com.android.settings': '设置',
  'tasks.app.com.google.android.deskclock': '时钟',
  'tasks.app.com.android.deskclock': '时钟',
  'tasks.app.com.google.android.calculator': '计算器',
  'tasks.app.com.android.calculator2': '计算器',
  'tasks.app.com.google.android.apps.photos': '相册',
  'tasks.app.com.google.android.calendar': '日历',
  'tasks.app.com.google.android.keep': 'Keep 笔记',
  'tasks.app.com.android.vending': 'Play 商店',
  'tasks.app.com.google.android.apps.messaging': '信息',
  'tasks.app.com.tencent.mm': '微信',
  'tasks.app.com.xingin.xhs': '小红书',
  'tasks.app.com.sankuai.meituan': '美团',
  'tasks.app.com.dianping.v1': '大众点评',
  'tasks.app.tv.danmaku.bili': '哔哩哔哩',
  'tasks.app.com.eg.android.AlipayGphone': '支付宝',
  'tasks.app.com.netease.cloudmusic': '网易云音乐',
  'tasks.app.com.spotify.music': 'Spotify',
  'tasks.app.com.tencent.mobileqq': 'QQ',
  'tasks.app.com.tencent.wework': '企业微信',
  'tasks.app.com.alibaba.android.rimet': '钉钉',
  'tasks.app.com.ss.android.lark': '飞书',
  'tasks.app.com.ss.android.ugc.aweme': '抖音',
  'tasks.app.com.smile.gifmaker': '快手',
  'tasks.app.com.tencent.weread': '微信读书',
  'tasks.app.com.hpbr.bosszhipin': 'BOSS直聘',
  'tasks.app.com.xunmeng.pinduoduo': '拼多多',
  'tasks.app.com.taobao.taobao': '淘宝',
  'tasks.app.com.taobao.idlefish': '闲鱼',
  'tasks.app.com.sina.weibo': '微博',
  'tasks.app.com.zhihu.android': '知乎',
  'tasks.app.com.ximalaya.ting.android': '喜马拉雅',
  'tasks.app.com.tencent.qqlive': '腾讯视频',
  'tasks.app.com.qiyi.video': '爱奇艺',
  'tasks.app.com.youku.phone': '优酷',
  'tasks.app.org.telegram.messenger': 'Telegram',
  'tasks.app.com.whatsapp': 'WhatsApp',
  'tasks.app.com.twitter.android': 'X',
  'tasks.app.com.instagram.android': 'Instagram',
  'tasks.app.com.facebook.katana': 'Facebook',
  'tasks.app.com.discord': 'Discord',
  'tasks.app.com.Slack': 'Slack',
  'tasks.app.com.microsoft.teams': 'Teams',
  'tasks.app.com.linkedin.android': 'LinkedIn',
  'tasks.app.jp.naver.line.android': 'LINE',
  'tasks.app.org.thoughtcrime.securesms': 'Signal',
  'tasks.app.com.tencent.lolm': '英雄联盟手游',
  'tasks.app.com.sup.android.superb': '皮皮虾',
  'tasks.app.com.zhaopin.social': '智联招聘',
  'tasks.app.com.ss.android.ugc.tiktok.pro': 'TikTok',
  'tasks.app.com.xiaomi.shop': '小米商城',
  'tasks.app.com.unionpay': '云闪付',
  'tasks.app.com.iflytek.inputmethod.miui': '讯飞输入法',
  'tasks.app.com.duokan.phone.remotecontroller': '万能遥控',
  'tasks.app.com.mfashiongallery.emag': '小米画报',
  'tasks.app.com.tailscale.ipn': 'Tailscale',
  'tasks.app.com.autonavi.minimap': '高德地图',
  'tasks.app.com.tencent.wemeet.app': '腾讯会议',
  'tasks.app.com.baidu.netdisk': '百度网盘',
  'tasks.app.com.xiaomi.smarthome': '米家',
  'tasks.app.notion.id': 'Notion',
  'tasks.app.com.xiaomi.gamecenter': '小米游戏中心',
  'tasks.app.com.xiaomi.scanner': '小米扫描',
  'tasks.app.com.android.adbkeyboard': 'ADB 键盘',
  'tasks.app.com.android.soundrecorder': '录音机',
  'tasks.app.com.espressif.provble': 'ESP 配网',
  'tasks.app.cn.xiaolongonly.andpodsop': 'AndPods',
  'tasks.app.com.artemis.helper': 'Artemis 助手',
  'tasks.app.com.alo7.android.student': '51Talk',
  'tasks.app.com.bluelight.elevatorguard': '电梯卫士',
  'tasks.app.com.youtu.app': '优图',
  'tasks.app.com.miui.screenrecorder': '屏幕录制',
  'tasks.app.com.miui.compass': '指南针',
  'tasks.app.com.miui.calculator': '计算器',
  'tasks.app.com.miui.weather2': '天气',
  'tasks.app.com.miui.cleanmaster': '垃圾清理',
  'tasks.app.com.miui.virtualsim': '虚拟SIM'
};
