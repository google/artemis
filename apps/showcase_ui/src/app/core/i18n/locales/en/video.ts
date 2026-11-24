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
export const EN_VIDEO: MessageDict = {
  'video.header.live': 'Live Device Screen',
  'video.header.stepReplay': 'Step Replay ({progress})',
  'video.header.preparing': 'Preparing Recording',
  'video.header.screenRecording': 'Screen Recording',
  'video.header.minimize': 'Minimize',
  'video.header.restore': 'Restore',
  'video.header.theaterMode': 'Theater Mode',
  'video.header.exitTheater': 'Exit Theater',
  'video.header.theaterAria': 'Theater',
  'video.mode.video.label': 'Video',
  'video.mode.video.title': 'Video Recording',
  'video.mode.steps.label': 'Steps',
  'video.mode.steps.title': 'Step Screenshot Replay',
  'video.live.badge': 'LIVE',
  'video.live.refresh': 'Refresh Live Stream',
  'video.live.connecting.title': 'Device Stream Connecting',
  'video.live.connecting.desc': 'Waiting for ADB device screen stream...',
  'video.live.reconnect': 'Reconnect',
  'video.loading.preparing': 'Preparing screen recording...',
  'video.loading.loading': 'Loading screen recording...',
  'video.loading.finalizing': 'Finalizing screen recording...',
  'video.step.notice': 'Screen recording unavailable. Replaying step-by-step screenshots.',
  'video.step.loading': 'Loading screenshot...',
  'video.step.error': 'Screenshot preview unavailable for this step',
  'video.step.badge': 'Step {number}',
  'video.step.pre.label': 'Pre',
  'video.step.post.label': 'Post',
  'video.step.pre.title': 'View screen before action (with touch coordinates)',
  'video.step.post.title': 'View resulting screen after action executed',
  'video.step.pin': 'Pin details card (keep always visible)',
  'video.step.unpin': 'Unpin details card (auto-hide on mouse leave)',
  'video.step.tick': 'Step {number}: {title}',
  'video.step.counter': 'Step {current} / {total}',
  'video.step.openImage': 'Open image in new tab',
  'video.step.clickHint': 'Click to view image in new tab',
  'video.ctrl.play': 'Play',
  'video.ctrl.pause': 'Pause',
  'video.ctrl.playSlideshow': 'Play Slideshow',
  'video.ctrl.prevStep': 'Previous Step',
  'video.ctrl.nextStep': 'Next Step',
  'video.ctrl.replay': 'Replay from start',
  'video.ctrl.speedTitle': 'Speed: {rate}x (Click to cycle)',
  'video.ctrl.loopOn': 'Loop enabled',
  'video.ctrl.loopOff': 'Enable loop',
  'video.ctrl.mute': 'Mute',
  'video.ctrl.unmute': 'Unmute',
  'video.ctrl.openVideo': 'Open video in new tab',
  'video.empty.failedTitle': 'Recording Playback Failed',
  'video.empty.noVideoTitle': 'No Video Recording Available',
  'video.empty.failedDesc': 'The finalized recording could not be played.',
  'video.empty.noVideoDesc': 'No screen recording was found for this task.',
  'video.empty.finalizeFailed': 'Recording finalization failed.',
  'video.empty.loadFailed': 'Unable to load the screen recording.',
  'video.empty.timedOut': 'Recording finalization timed out. You can retry.'
};
