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
export const EN_TASKS: MessageDict = {
  // Task titles / descriptions / tags
  'tasks.maps_coffee.title': 'Find Specialty Coffee',
  'tasks.maps_coffee.description': 'Search nearby top-rated cafes in Google Maps',
  'tasks.maps_coffee.tag': 'Maps',

  'tasks.pro_commute_share.title': 'Commute ETA & Message Draft',
  'tasks.pro_commute_share.description':
    'Check transit time on Maps and draft arrival ETA in Messages',
  'tasks.pro_commute_share.tag': 'Maps + Messages',

  'tasks.gmail_receipts.title': 'Search Order Receipts',
  'tasks.gmail_receipts.description':
    'Find recent flight or delivery confirmation emails in Gmail',
  'tasks.gmail_receipts.tag': 'Gmail',

  'tasks.pro_email_to_calendar.title': 'Email Itinerary to Calendar',
  'tasks.pro_email_to_calendar.description':
    'Extract flight or event dates from Gmail and schedule in Calendar',
  'tasks.pro_email_to_calendar.tag': 'Gmail + Calendar',

  'tasks.chrome_research.title': 'Search AI News Breakthroughs',
  'tasks.chrome_research.description':
    'Search latest multimodal AI developments in Chrome browser',
  'tasks.chrome_research.tag': 'Chrome',

  'tasks.pro_research_keep.title': 'Product Research & Notes Note',
  'tasks.pro_research_keep.description':
    'Compare top 3 headphones on Chrome and record comparison in Keep',
  'tasks.pro_research_keep.tag': 'Chrome + Keep',

  'tasks.youtube_lofi.title': 'Play Lo-Fi Music Radio',
  'tasks.youtube_lofi.description': 'Search and play a Lo-Fi hip hop live stream on YouTube',
  'tasks.youtube_lofi.tag': 'YouTube',

  'tasks.settings_display_wifi.title': 'Dark Mode & Wi-Fi Check',
  'tasks.settings_display_wifi.description':
    'Toggle dark theme and verify network connection in Settings',
  'tasks.settings_display_wifi.tag': 'Settings',

  'tasks.pro_settings_qa.title': 'Subsystem Health & Crash Probe',
  'tasks.pro_settings_qa.description':
    'Traverse Settings submenus to verify screens and check for crash dialogs',
  'tasks.pro_settings_qa.tag': 'Settings QA',

  'tasks.clock_timer.title': '25-Min Pomodoro Timer',
  'tasks.clock_timer.description': 'Start a 25-minute focus countdown timer in Clock app',
  'tasks.clock_timer.tag': 'Clock',

  'tasks.calc_gratuity.title': 'Split Bill & Calculate Tip',
  'tasks.calc_gratuity.description':
    'Calculate 18% gratuity on $186.40 for 3 people in Calculator',
  'tasks.calc_gratuity.tag': 'Calculator',

  'tasks.photos_inspect.title': 'Inspect Recent Screenshot',
  'tasks.photos_inspect.description': 'Open Google Photos and review the latest screenshot taken',
  'tasks.photos_inspect.tag': 'Photos',

  'tasks.wechat_browse.title': 'Check WeChat Messages',
  'tasks.wechat_browse.description': 'Open WeChat and view top recent chat conversations',
  'tasks.wechat_browse.tag': 'WeChat',

  'tasks.pro_wechat_to_calendar.title': 'WeChat Notice to Calendar',
  'tasks.pro_wechat_to_calendar.description':
    'Extract meeting notice from WeChat chat and add to Calendar',
  'tasks.pro_wechat_to_calendar.tag': 'WeChat + Calendar',

  'tasks.xhs_coffee_guide.title': 'RED Cafe Guide Search',
  'tasks.xhs_coffee_guide.description': 'Search trending specialty cafe reviews on Xiaohongshu',
  'tasks.xhs_coffee_guide.tag': 'Xiaohongshu',

  'tasks.meituan_ramen_search.title': 'Meituan Food Search',
  'tasks.meituan_ramen_search.description':
    'Search top-rated Ramen nearby on Meituan or Dianping',
  'tasks.meituan_ramen_search.tag': 'Meituan',

  'tasks.bilibili_stream.title': 'Bilibili Tech Video',
  'tasks.bilibili_stream.description': 'Search and play an AI Agent tutorial video on Bilibili',
  'tasks.bilibili_stream.tag': 'Bilibili',

  'tasks.pro_playstore_review.title': 'Play Store App Review Study',
  'tasks.pro_playstore_review.description':
    'Compare top task management apps and ratings on Google Play',
  'tasks.pro_playstore_review.tag': 'Play Store',

  // App display names (by package)
  'tasks.app.com.google.android.apps.maps': 'Maps',
  'tasks.app.com.google.android.gm': 'Gmail',
  'tasks.app.com.android.chrome': 'Chrome',
  'tasks.app.com.google.android.youtube': 'YouTube',
  'tasks.app.com.android.settings': 'Settings',
  'tasks.app.com.google.android.deskclock': 'Clock',
  'tasks.app.com.android.deskclock': 'Clock',
  'tasks.app.com.google.android.calculator': 'Calculator',
  'tasks.app.com.android.calculator2': 'Calculator',
  'tasks.app.com.google.android.apps.photos': 'Photos',
  'tasks.app.com.google.android.calendar': 'Calendar',
  'tasks.app.com.google.android.keep': 'Keep Notes',
  'tasks.app.com.android.vending': 'Play Store',
  'tasks.app.com.google.android.apps.messaging': 'Messages',
  'tasks.app.com.tencent.mm': 'WeChat',
  'tasks.app.com.xingin.xhs': 'Xiaohongshu',
  'tasks.app.com.sankuai.meituan': 'Meituan',
  'tasks.app.com.dianping.v1': 'Dianping',
  'tasks.app.tv.danmaku.bili': 'Bilibili',
  'tasks.app.com.eg.android.AlipayGphone': 'Alipay',
  'tasks.app.com.netease.cloudmusic': 'NetEase Music',
  'tasks.app.com.spotify.music': 'Spotify',
  'tasks.app.com.tencent.mobileqq': 'QQ',
  'tasks.app.com.tencent.wework': 'WeCom',
  'tasks.app.com.alibaba.android.rimet': 'DingTalk',
  'tasks.app.com.ss.android.lark': 'Feishu',
  'tasks.app.com.ss.android.ugc.aweme': 'TikTok',
  'tasks.app.com.smile.gifmaker': 'Kuaishou',
  'tasks.app.com.tencent.weread': 'WeRead',
  'tasks.app.com.hpbr.bosszhipin': 'BOSS Zhipin',
  'tasks.app.com.xunmeng.pinduoduo': 'Pinduoduo',
  'tasks.app.com.taobao.taobao': 'Taobao',
  'tasks.app.com.taobao.idlefish': 'Xianyu',
  'tasks.app.com.sina.weibo': 'Weibo',
  'tasks.app.com.zhihu.android': 'Zhihu',
  'tasks.app.com.ximalaya.ting.android': 'Ximalaya',
  'tasks.app.com.tencent.qqlive': 'Tencent Video',
  'tasks.app.com.qiyi.video': 'iQIYI',
  'tasks.app.com.youku.phone': 'Youku',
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
  'tasks.app.com.tencent.lolm': 'LoL Mobile',
  'tasks.app.com.sup.android.superb': 'Pipixia',
  'tasks.app.com.zhaopin.social': 'Zhaopin',
  'tasks.app.com.ss.android.ugc.tiktok.pro': 'TikTok',
  'tasks.app.com.xiaomi.shop': 'Xiaomi Shop',
  'tasks.app.com.unionpay': 'UnionPay',
  'tasks.app.com.iflytek.inputmethod.miui': 'iFlytek IME',
  'tasks.app.com.duokan.phone.remotecontroller': 'Mi Remote',
  'tasks.app.com.mfashiongallery.emag': 'Mi Wallpaper',
  'tasks.app.com.tailscale.ipn': 'Tailscale',
  'tasks.app.com.autonavi.minimap': 'Amap',
  'tasks.app.com.tencent.wemeet.app': 'Tencent Meeting',
  'tasks.app.com.baidu.netdisk': 'Baidu Netdisk',
  'tasks.app.com.xiaomi.smarthome': 'Mi Home',
  'tasks.app.notion.id': 'Notion',
  'tasks.app.com.xiaomi.gamecenter': 'Mi Game Center',
  'tasks.app.com.xiaomi.scanner': 'Mi Scanner',
  'tasks.app.com.android.adbkeyboard': 'ADB Keyboard',
  'tasks.app.com.android.soundrecorder': 'Recorder',
  'tasks.app.com.espressif.provble': 'ESP BLE',
  'tasks.app.cn.xiaolongonly.andpodsop': 'AndPods',
  'tasks.app.com.artemis.helper': 'Artemis Helper',
  'tasks.app.com.alo7.android.student': '51Talk',
  'tasks.app.com.bluelight.elevatorguard': 'Elevator Guard',
  'tasks.app.com.youtu.app': 'Youtu',
  'tasks.app.com.miui.screenrecorder': 'Screen Recorder',
  'tasks.app.com.miui.compass': 'Compass',
  'tasks.app.com.miui.calculator': 'Calculator',
  'tasks.app.com.miui.weather2': 'Weather',
  'tasks.app.com.miui.cleanmaster': 'Cleaner',
  'tasks.app.com.miui.virtualsim': 'Virtual SIM'
};
