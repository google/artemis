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

/** Home page (launcher + system setup guide). */
export const EN_HOME: MessageDict = {
  // Hero
  'home.hero.title': 'What would you like to do on your phone?',

  // Top view mode tabs
  'home.tabs.setup': 'System Setup & Prerequisites',
  'home.tabs.launch': 'Launch Autonomous Task',

  // Step 1: System & environment
  'home.env.title': 'System & Environment',
  'home.env.desc': 'Core tools, Android debug bridge, and video recording runtime',
  'home.env.recheckTitle': 'Re-check all system dependencies',
  'home.env.checking': 'Checking...',
  'home.env.recheck': 'Re-check',
  'home.env.autoSetup': 'Automated Dependency Setup',
  'home.env.installHint':
    'Run in terminal to install ADB, FFmpeg, scrcpy, and project dependencies:',
  'home.env.checkingDots': 'Checking…',
  'home.env.python': 'Python Runtime',
  'home.env.adbTools': 'Android Platform-Tools',
  'home.env.adbInstalled': 'ADB Installed',
  'home.env.adbMissing': 'ADB Missing',
  'home.env.sysConfig': 'System Configuration',
  'home.env.configValid': 'Config Valid',
  'home.env.videoToolchain': 'Video Toolchain',
  'home.env.ffmpegScrcpy': 'FFmpeg & scrcpy',

  // Step 2: AI model setup
  'home.model.title': 'AI Model Setup',
  'home.model.desc': 'Google Gemini or custom LLM providers (OpenAI, Claude, Ollama)',
  'home.model.recommended': 'Recommended',
  'home.model.geminiDesc': 'Fast multimodal reasoning with free API key from Google AI Studio.',
  'home.model.customTitle': 'Custom Configuration',
  'home.model.customDescPre': 'Define models in',
  'home.model.customDescMid': '& keys in',
  'home.model.customDescPost': '(OpenAI, Claude, Ollama).',
  'home.model.geminiKeyLabel': 'Enter Gemini API Key:',
  'home.model.getFreeKey': 'Get Free API Key (Google AI Studio)',
  'home.model.geminiKeyPlaceholder': 'Enter Gemini API Key (e.g. AIzaSy...)',
  'home.model.ocrKeyPlaceholder': 'Enter Vision OCR API Key (e.g. AIzaSy...)',
  'home.model.maskKey': 'Mask Key',
  'home.model.showPlaintext': 'Show Plaintext',
  'home.model.copyApiKey': 'Copy API Key',
  'home.model.verifyingSaving': 'Verifying & Saving...',
  'home.model.clearing': 'Clearing...',
  'home.model.clearKey': 'Clear Key',
  'home.model.saveApply': 'Save & Apply',
  'home.model.saveKey': 'Save Key',
  'home.model.testGeminiTitle': 'Test if Gemini API key is valid',
  'home.model.testOcrTitle': 'Test if Vision OCR key is valid',
  'home.model.testing': 'Testing...',
  'home.model.testKey': 'Test Key',
  'home.model.geminiSaved': '✓ Gemini API key verified & saved successfully.',
  'home.model.geminiSaveFailed': 'Failed to update Gemini API key.',
  'home.model.geminiCleared': '✓ Gemini API key cleared.',
  'home.model.geminiClearFailed': 'Failed to clear Gemini API key.',
  'home.model.geminiValid': '✓ Gemini API key is valid!',
  'home.model.geminiVerifyFailed': 'Gemini API key verification failed.',
  'home.model.geminiTestFailed': 'Gemini API key test failed.',
  'home.model.ocrSaved': '✓ Vision OCR API key verified & saved.',
  'home.model.ocrSaveFailed': 'Failed to update Vision OCR key.',
  'home.model.ocrCleared': '✓ Vision OCR API key cleared.',
  'home.model.ocrClearFailed': 'Failed to clear Vision OCR key.',
  'home.model.ocrValid': '✓ Vision OCR API key is valid!',
  'home.model.ocrVerifyFailed': 'Vision OCR API key verification failed.',
  'home.model.ocrTestFailed': 'Vision OCR API key test failed.',

  // Optional OCR enhancement
  'home.ocr.optionalTitle': 'Optional: Google Cloud Vision OCR',
  'home.ocr.configured': 'OCR Configured',
  'home.ocr.helpDesc':
    'Provides screen text coordinate grounding to improve element detection and interaction accuracy on text-heavy apps.',
  'home.ocr.keyLabel': 'Cloud Vision API Key:',

  // Custom config inspector
  'home.config.activeTitle': 'Active Model Configuration',
  'home.config.definedIn': 'Defined in',
  'home.config.copyFilePath': 'Copy file path',
  'home.config.copyPath': 'Copy Path',
  'home.config.hideJsonc': 'Hide JSONC',
  'home.config.viewJsonc': 'View JSONC',
  'home.config.defaultModel': 'Default Model',
  'home.config.fallbackModel': 'Fallback Model',
  'home.config.envTitle': 'Environment Variables & API Keys',
  'home.config.loadedFrom': 'Loaded from',
  'home.config.configured': 'Configured',
  'home.config.notSet': 'Not Set',

  // Step 3: Android device & emulator connection
  'home.device.title': 'Android Device & Emulator Connection',
  'home.device.desc': 'Local emulator, attached phone, wireless device, or another ADB server',
  'home.device.hideOptions': 'Hide Options',
  'home.device.changeConnection': 'Change Connection',
  'home.device.refreshTitle': 'Refresh devices without stopping the remote ADB server',
  'home.device.restartTitle': 'Restart local ADB daemon',
  'home.device.restarting': 'Restarting...',
  'home.device.refreshDevices': 'Refresh Devices',
  'home.device.restartAdb': 'Restart ADB',
  'home.device.devicesRefreshed': 'Devices Refreshed ✓',
  'home.device.adbRefreshed': 'ADB Refreshed ✓',
  'home.device.restartFailed': 'Restart Failed',
  'home.device.virtualDevice': 'Virtual Device',
  'home.device.remoteVia': 'Remote via',
  'home.device.connected': 'Connected',
  'home.device.selectActive': 'Select Active Device:',
  'home.device.active': '✓ Active',

  // Emulator boot tracker
  'home.emulator.launching': 'Launching Android Emulator:',
  'home.emulator.osBooting': 'OS Booting',
  'home.emulator.starting': 'Starting',
  'home.emulator.initializing': 'Initializing Android Virtual Device...',
  'home.emulator.hideLogs': 'Hide Logs',
  'home.emulator.viewLogs': 'View Boot Logs',
  'home.emulator.terminateTitle': 'Terminate emulator process',
  'home.emulator.stop': 'Stop',
  'home.emulator.step1': '1. Process Start',
  'home.emulator.step2': '2. ADB Handshake',
  'home.emulator.step3': '3. Android OS Boot',
  'home.emulator.step4': '4. Ready',
  'home.emulator.percentComplete': '{percent}% Complete',
  'home.emulator.elapsed': 'Elapsed: {seconds}s',
  'home.emulator.bootTip':
    'Android virtualization cold boot usually takes 20-45 seconds. Live progress is actively tracked above—please do not click launch repeatedly.',
  'home.emulator.consoleStream': 'Emulator Console Stream (stdout / stderr)',
  'home.emulator.copyLogs': 'Copy Logs',
  'home.emulator.waitingOutput': 'Waiting for process output...',
  'home.emulator.failedTitle': 'Emulator Launch Failed',
  'home.emulator.failedDesc':
    'The Android emulator process failed to start or crashed during initialization.',
  'home.emulator.dismissTitle': 'Dismiss error',
  'home.emulator.failureLogs': 'Process Output / Failure Logs:',
  'home.emulator.retryLaunch': 'Retry Launch ({name})',
  'home.emulator.restartAdbServer': 'Restart ADB Server',
  'home.emulator.dismiss': 'Dismiss',
  'home.emulator.spawning': 'Spawning emulator process...',
  'home.emulator.initiatingLog': 'Initiating launch for AVD: {name}...',
  'home.emulator.initiateFailed': 'Failed to initiate launch.',
  'home.emulator.startFailed': 'Failed to start emulator process.',
  'home.emulator.stage.idle': 'Ready to launch',
  'home.emulator.stage.starting': 'Spawning emulator process...',
  'home.emulator.stage.waitingAdb': 'Waiting for ADB handshake...',
  'home.emulator.stage.booting': 'Android system booting...',
  'home.emulator.stage.ready': 'Emulator is ready',
  'home.emulator.stage.failed': 'Emulator launch failed',
  'home.emulator.stage.stopped': 'Emulator stopped',

  // Connection method nav cards
  'home.conn.emulator': 'Android Emulator',
  'home.conn.avdAvailable': '{count} local virtual device(s) available',
  'home.conn.launchLocal': 'Launch a local Android Virtual Device',
  'home.conn.usb': 'USB Cable',
  'home.conn.usbDesc': 'Connect physical phone via USB',
  'home.conn.wifi': 'Wireless ADB',
  'home.conn.wifiDesc': 'Connect over local Wi-Fi',
  'home.conn.remote': 'Remote Computer',
  'home.conn.remoteDesc': 'Phone connected to another computer',
  'home.conn.remoteActivePre': 'Artemis is currently using',
  'home.conn.remoteActivePost':
    '. Switch to local ADB before using a local emulator, USB cable, or Wireless ADB.',
  'home.conn.switching': 'Switching...',
  'home.conn.useLocal': 'Use Local ADB',

  // Installed AVD list & emulator setup guide
  'home.avd.installedTitle': 'Installed Virtual Devices (AVD)',
  'home.avd.available': '{count} Available',
  'home.avd.launchingTip': 'An emulator is currently launching...',
  'home.avd.launchTip': 'Launch {name}',
  'home.avd.launch': 'Launch',
  'home.avd.noneTitle': 'No Android Virtual Devices (AVD) Detected',
  'home.avd.noneDesc':
    'Follow the step-by-step instructions below to install and start an emulator:',
  'home.avd.studioGui': 'Android Studio (GUI)',
  'home.avd.cli': 'Command Line (CLI)',
  'home.avd.s1Title': 'Install Android Studio',
  'home.avd.s1DescPre': 'Download from',
  'home.avd.s1DescMid': 'for',
  'home.avd.s1DescPost': 'and install.',
  'home.avd.s2Title': 'Open Device Manager',
  'home.avd.s2DescPre': 'On Studio welcome screen, open',
  'home.avd.s2DescMid': '(or',
  'home.avd.s2DescPost': ').',
  'home.avd.s3Title': 'Create Virtual Device',
  'home.avd.s3DescPre': 'Click',
  'home.avd.s3DescMid1': ', choose',
  'home.avd.s3DescMid2': ', select',
  'home.avd.s3DescMid3': ', and click',
  'home.avd.s3DescPost': '.',
  'home.avd.s4Title': 'Launch Emulator',
  'home.avd.s4DescPre': 'Click ▶',
  'home.avd.s4DescPost':
    'in Device Manager. Artemis will detect and connect to it automatically!',
  'home.avd.cli2Title': 'Download Emulator & System Image (API 34)',
  'home.avd.cli2Desc': 'Install Android 14 Google APIs system image using SDK Manager:',
  'home.avd.cli3Title': 'Create Virtual Device (Pixel 8 AVD)',
  'home.avd.cli3DescPre': 'Initialize a new Android Virtual Device named',
  'home.avd.cli3DescPost': ':',
  'home.avd.cli4Title': 'Start the Emulator',
  'home.avd.cli4DescPre': 'Launch the virtual device (or add',
  'home.avd.cli4DescPost': 'for headless execution):',

  // USB connection guide
  'home.usb.intro': 'Connect your Android phone via USB cable and enable USB Debugging:',
  'home.usb.s1Title': 'Connect USB Cable',
  'home.usb.s1Desc': 'Plug your Android phone into this computer with a data cable.',
  'home.usb.s2Title': 'Enable Developer Options',
  'home.usb.s2DescPre': 'In phone',
  'home.usb.s2DescMid': ', tap',
  'home.usb.s2DescPost': '7 times.',
  'home.usb.s3Title': 'Enable USB Debugging',
  'home.usb.s3DescPre': 'In',
  'home.usb.s3DescMid': ', turn',
  'home.usb.s3DescPost': 'ON.',
  'home.usb.s4Title': 'Authorize Computer',
  'home.usb.s4DescPre': 'Check',
  'home.usb.s4DescMid': 'and tap',
  'home.usb.s4DescPost': 'on the phone prompt.',

  // Wireless ADB guide
  'home.wifi.intro': 'Connect your phone and computer on the same Wi-Fi network:',
  'home.wifi.ipLabel': 'Device IP Address',
  'home.wifi.ipPlaceholder': 'e.g. 192.168.1.108',
  'home.wifi.portLabel': 'Port',
  'home.wifi.connecting': 'Connecting...',
  'home.wifi.connect': 'Connect',
  'home.wifi.findIpPre': 'Find IP & port in phone',
  'home.wifi.findIpPost': '.',
  'home.wifi.connectedTo': 'Connected to {host}:{port}!',
  'home.wifi.errRemote': 'Switch to local ADB before connecting a Wireless ADB device.',
  'home.wifi.errInvalidIp': 'Please enter a valid IP address.',
  'home.wifi.errConnectFailed': 'Connection failed. Please check phone IP & Wi-Fi.',
  'home.wifi.errConnectFailedShort': 'Failed to connect. Please check adb connection.',

  // Remote ADB server guide
  'home.remote.intro':
    'Enter the host and port of an ADB server endpoint that this computer can access, so Artemis can discover and control a phone physically connected to another computer.',
  'home.remote.hostLabel': 'ADB Server Host',
  'home.remote.portLabel': 'ADB Server Port',
  'home.remote.checking': 'Checking...',
  'home.remote.testConnection': 'Test Connection',
  'home.remote.remember': 'Remember this endpoint for future Artemis launches',
  'home.remote.ready': 'Ready',
  'home.remote.connecting': 'Connecting...',
  'home.remote.useConnection': 'Use Connection',
  'home.remote.useAnyway': 'Use Anyway',
  'home.remote.explanation':
    'Artemis sends all ADB commands to this server instead of the default local server. Any phone visible to that server becomes available to Artemis.',
  'home.remote.errNoHost': 'Enter the host name or IP address of the ADB server.',
  'home.remote.errBadPort': 'Enter a port between 1 and 65535.',
  'home.remote.errTestFailed': 'Unable to test the ADB server endpoint.',
  'home.remote.errTestFirst': 'Test the endpoint before using it.',
  'home.remote.errUseFailed': 'Unable to use the ADB server endpoint.',
  'home.remote.errSwitchLocalFailed': 'Unable to switch back to the local ADB server.',

  // Locked / unauthorized / ADB missing states
  'home.locked.title': 'Device Is Locked',
  'home.locked.unknownTitle': 'Unable to Verify Lock State',
  'home.locked.checking': 'Checking...',
  'home.locked.checkAgain': 'Check Again',
  'home.unauth.title': 'USB Debugging Authorization Pending',
  'home.unauth.descPre':
    'Your Android device was detected, but it requires authorization. Please unlock your phone screen and tap',
  'home.unauth.descPost': '.',
  'home.unauth.restartCheck': 'Restart ADB & Check',
  'home.adb.notFound': 'Android Platform Tools (adb) not found.',
  'home.adb.notFoundHint': 'Please install ADB on your operating system:',
  'home.adb.detected': 'Detected',

  // Ready banner
  'home.ready.title': 'System Ready for Autonomous Tasks',
  'home.ready.desc':
    'All dependencies, AI model credentials, and Android device are verified and ready to run.',

  // Task launcher / composer
  'home.launcher.lockedWarning':
    'Android device is locked. Unlock it and enter the home screen before running a task.',
  'home.launcher.prereqWarning':
    'Prerequisites incomplete: runtime, credentials, or Android device is not ready. Click here to open Setup Guide.',
  'home.launcher.intentPre': 'Continuous monitoring or complex task detected. Recommended:',
  'home.launcher.intentProMode': 'Pro Mode',
  'home.launcher.switchToPro': 'Switch to Pro',
  'home.task.placeholder':
    'Describe what you want to achieve on your phone (e.g. Open Gmail and search for latest emails)...',
  'home.launcher.flashDescPre': 'Token-efficient, rapid',
  'home.launcher.flashDescSpeed': '3–5s/step',
  'home.launcher.flashDescPost':
    'decisions straight from the live screen. Best for everyday tasks with a clear path, however long they run.',
  'home.launcher.flashLimitation': '(No plan, no result check, no ADB commands)',
  'home.launcher.proDescPre':
    'Plans first, checks its results and recovers when a tap is blocked. Handles',
  'home.launcher.proDescSteps': '100+ step',
  'home.launcher.proDescMid': 'workflows and live phone monitoring (',
  'home.launcher.proDescLatency': '15–40s',
  'home.launcher.proDescPost': '/ step).',
  'home.launcher.flashTitle':
    'Flash: fast single-look loop for everyday app tasks (3–5s/step)',
  'home.launcher.proTitle':
    'Pro: plans first, checks results and recovers from blocked steps. For long or complex tasks (15–40s/step)',
  'home.launcher.charCount': '{count} chars',
  'home.launcher.unlockTitle': 'Unlock the Android device before running',
  'home.launcher.setupTitle': 'Complete System Setup before running',
  'home.launcher.runTitle': 'Run task',
  'home.launcher.starting': 'Starting...',
  'home.launcher.runTask': 'Run Task',
  'home.launcher.errNoGoal': 'Please enter a task goal before running.',
  'home.launcher.errNotReady':
    'System prerequisites are not satisfied. Please review System Setup first.',
  'home.launcher.errSubmitFailed': 'Failed to submit task. Please check server connection.',

  // Pro expected output
  'home.outputter.title': 'Expected Output',
  'home.outputter.optional': '(Optional)',
  'home.outputter.placeholder':
    "Specify expected output or schema (e.g. 'Extract SMS verification code as JSON' or 'Summary of discounts and total price')...",
  'home.outputter.clearTitle': 'Clear expected output',

  // Pro tuning
  'home.tuning.proSettings': 'Pro settings',
  'home.tuning.reset': 'Reset',
  'home.tuning.resetTitle': 'Back to the defaults',
  'home.tuning.verifyName': 'Result check',
  'home.tuning.verifyEndOff': 'Off',
  'home.tuning.verifyEndStrict': 'Strict',
  'home.tuning.exploreName': 'Screen reading',
  'home.tuning.exploreEndFaster': 'Faster',
  'home.tuning.exploreEndSharper': 'Sharper',
  'home.tuning.whatHappens': 'What happens',
  'home.tuning.notIncluded': 'Not included',
  'home.tuning.useItFor': 'Use it for',

  // Pro tuning level copy (verification)
  'home.tuning.verify.off.label': 'Off',
  'home.tuning.verify.off.tagline': 'No checking. The run ends as soon as the task looks done.',
  'home.tuning.verify.off.latency': 'no extra time',
  'home.tuning.verify.off.runs.0': 'Each step is treated as finished the moment it is carried out.',
  'home.tuning.verify.off.runs.1': 'You get the full action trace, but no pass / fail verdict.',
  'home.tuning.verify.off.skips.0': 'Nothing is double-checked and nothing is retried.',
  'home.tuning.verify.off.bestFor':
    'Quick tries and demos, when you only want to watch what happens.',
  'home.tuning.verify.final.label': 'At the end',
  'home.tuning.verify.final.tagline':
    'One check of the finished result against your goal. This is the default.',
  'home.tuning.verify.final.latency': 'adds about 20–60 s at the end',
  'home.tuning.verify.final.runs.0':
    'When the task finishes, the final screen, the step history and the device state are compared with what you asked for.',
  'home.tuning.verify.final.runs.1':
    'If the result does not match, the task goes back and tries to fix it, up to 3 times.',
  'home.tuning.verify.final.skips.0': 'Nothing is checked while the task is still running.',
  'home.tuning.verify.final.bestFor':
    'Everyday tasks: an honest pass / fail without slowing the run down.',
  'home.tuning.verify.checkpoints.label': 'Every step',
  'home.tuning.verify.checkpoints.tagline':
    'Each step is checked as soon as it is done, plus the final check.',
  'home.tuning.verify.checkpoints.latency':
    'a short check after each step, done in the background',
  'home.tuning.verify.checkpoints.runs.0':
    'Every step is checked right after it completes, using the screenshots from that moment.',
  'home.tuning.verify.checkpoints.runs.1':
    'If a step went wrong, it gets fixed before moving on (up to 2 tries per step).',
  'home.tuning.verify.checkpoints.runs.2':
    'A failed test condition is written down and the task keeps going.',
  'home.tuning.verify.checkpoints.runs.3': 'The final check still runs at the end.',
  'home.tuning.verify.checkpoints.bestFor':
    'Long tasks where one early mistake would spoil everything after it.',
  'home.tuning.verify.strict.label': 'Strict',
  'home.tuning.verify.strict.tagline':
    'Every step is checked, with more retries. The first failed test stops the run.',
  'home.tuning.verify.strict.latency': 'slowest: more checks and more retries',
  'home.tuning.verify.strict.runs.0':
    'Each check takes longer and gets more attempts: 4 fixes per step and 5 at the end.',
  'home.tuning.verify.strict.runs.1':
    'The first failed test condition stops the run immediately, with the evidence attached.',
  'home.tuning.verify.strict.bestFor':
    'Release checks and regression runs, where a wrong pass is never acceptable.',

  // Pro tuning level copy (explorer)
  'home.tuning.explore.flash.label': 'Quick glance',
  'home.tuning.explore.flash.tagline': 'Finds buttons and text on the screen in a single look.',
  'home.tuning.explore.flash.latency': '1 look per search',
  'home.tuning.explore.flash.runs.0':
    'Something on screen is asked for by name, icon or colour and its position comes back straight away.',
  'home.tuning.explore.flash.runs.1': 'Several things can be looked up at once.',
  'home.tuning.explore.flash.skips.0': 'No zooming in and no second try.',
  'home.tuning.explore.flash.bestFor': 'Ordinary apps with clearly labelled buttons, icons and text.',
  'home.tuning.explore.pro.label': 'Second look',
  'home.tuning.explore.pro.tagline':
    'Takes up to 3 looks, thinking in between, before answering.',
  'home.tuning.explore.pro.latency': 'up to 3 looks per search',
  'home.tuning.explore.pro.runs.0': 'The screen layout is read first, then the picture is searched.',
  'home.tuning.explore.pro.runs.1':
    'If the first try misses, a different approach is tried within the 3 looks.',
  'home.tuning.explore.pro.skips.0': 'Still no zooming into small areas, to keep searches short.',
  'home.tuning.explore.pro.bestFor':
    'Things described by where they are ("the switch next to Wi-Fi") or with unclear labels.',
  'home.tuning.explore.ultra.label': 'Close-up',
  'home.tuning.explore.ultra.tagline': 'Zooms into parts of the screen and takes up to 8 looks.',
  'home.tuning.explore.ultra.latency': 'up to 8 looks per search (slowest)',
  'home.tuning.explore.ultra.runs.0':
    'Parts of the screen can be cropped and magnified to read tiny text and crowded layouts piece by piece.',
  'home.tuning.explore.ultra.runs.1':
    'Later looks reuse the earlier ones, so they cost less time than they sound.',
  'home.tuning.explore.ultra.bestFor':
    'Crowded screens, tiny targets, charts and drawings, and checks where exact placement matters.',

  // Emulator hypervisor (CLI guide, OS aware)
  'home.emu.winTitle': 'Enable Windows Hypervisor Platform (WHPX)',
  'home.emu.winDesc': 'Enable Windows Hypervisor Platform in PowerShell (Run as Administrator):',
  'home.emu.macTitle': 'Verify macOS Hypervisor / Install Tools',
  'home.emu.macDesc':
    'macOS uses native Hypervisor.framework. Install SDK tools via Homebrew (or Studio):',
  'home.emu.linuxTitle': 'Enable KVM Hardware Acceleration (Linux)',
  'home.emu.linuxDesc': 'Ensure virtualization permissions are granted to your user account:',

  // Recommended tasks hub
  'home.recommended.title': 'Recommended Tasks',
  'home.recommended.all': 'All',
  'home.recommended.multiApp': 'Multi-App',
  'home.recommended.monitor': 'Monitor',
  'home.recommended.discoverTitle': 'Discover more tasks',
  'home.recommended.shuffle': 'Shuffle',
  'home.recommended.usesPro': 'Uses ARTEMIS Pro (Multi-Agent Cognitive State Graph)',
  'home.recommended.usesFlash': 'Uses ARTEMIS Flash (Reactive Fast Loop)',
  'home.recommended.use': 'Use'
};
