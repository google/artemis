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

/** Execution / log stream: task queue, run info, steps, tools and the planning loader. */
export const EN_STREAM: MessageDict = {
  // Planning loader phrases (rotated while the next step is being planned).
  'stream.planning.nextStep': 'Planning next step...',
  'stream.planning.coordinates': 'Analyzing screen coordinates...',
  'stream.planning.neural': 'Consulting neural network...',
  'stream.planning.tacticalPlan': 'Formulating tactical action plan...',
  'stream.planning.decodeUi': 'Deciphering UI state & elements...',
  'stream.planning.pathways': 'Synthesizing decision pathways...',
  'stream.planning.calibrate': 'Calibrating next move...',
  'stream.planning.vectors': 'Aligning logical vectors...',
  'stream.planning.subgoals': 'Evaluating optimal sub-goals...',
  'stream.planning.sensory': 'Gathering sensory inputs...',
  'stream.planning.interaction': 'Computing next interaction...',
  'stream.planning.strategy': 'Optimizing execution strategy...',
  'stream.planning.outcomes': 'Simulating probable outcomes...',
  'stream.planning.intuition': 'Summoning AI intuition...',
  'stream.planning.command': 'Brewing the next command...',
  'stream.planning.moves': 'Strategizing tactical moves...',

  // Task queue dropdown.
  'stream.queue.title': 'Task Queue',
  'stream.queue.active': 'Active Queue ({count})',
  'stream.queue.empty': 'No active or queued tasks',
  'stream.queue.history': 'Past Runs & History ({count})',
  'stream.queue.emptyHistory': 'No past task history',

  // Task cards.
  'stream.task.device': 'Device: {device}',
  'stream.task.stop': 'Stop this task',
  'stream.task.delete': 'Delete this task',
  'stream.task.deleteConfirm': 'Are you sure you want to delete this task? This cannot be undone.',
  'stream.task.untitled': 'Unnamed Task',
  'stream.task.id': 'ID: {id}',

  // Notes & plans dropdown.
  'stream.notes.title': 'Notes & Plans',
  'stream.notes.empty': 'No notes available for this session.',

  // Model chip and run info popover.
  'stream.model.architecture': 'Architecture:',
  'stream.model.arch.tooltip': 'Agent Architecture: {arch}',
  'stream.model.arch.tooltipWithLlm': 'Agent Architecture: {arch} · LLM: {llm} ({provider})',
  'stream.model.arch.pro': 'ARTEMIS Pro (Multi-Agent Cognitive State Graph)',
  'stream.model.arch.flash': 'ARTEMIS Flash (Reactive Fast Loop)',
  'stream.runInfo.title': 'Run info',
  'stream.runInfo.elapsed': 'Elapsed',
  'stream.runInfo.tokens': 'Tokens',
  'stream.runInfo.tokensBreakdown': '{input} in · {output} out',
  'stream.runInfo.context': 'Context',
  'stream.runInfo.ofTotal': 'of {total}',
  'stream.runInfo.resultCheck': 'Result check',
  'stream.runInfo.screenReading': 'Screen reading',
  'stream.runInfo.noFlashSettings': 'No extra settings for Flash.',
  'stream.runInfo.tuning.verify.off': 'Off',
  'stream.runInfo.tuning.verify.final': 'At the end',
  'stream.runInfo.tuning.verify.checkpoints': 'Every step',
  'stream.runInfo.tuning.verify.strict': 'Strict',
  'stream.runInfo.tuning.explore.flash': 'Quick glance',
  'stream.runInfo.tuning.explore.pro': 'Second look',
  'stream.runInfo.tuning.explore.ultra': 'Close-up',

  // Screen recording button.
  'stream.recording.recording': 'Recording...',
  'stream.recording.preparing': 'Preparing...',
  'stream.recording.play': 'Play Recording',
  'stream.recording.stepReplay': 'Step Replay',
  'stream.recording.failed': 'Recording Failed',
  'stream.recording.label': 'Screen Recording',
  'stream.recording.title.running': 'Task is currently running (Recording screen)',
  'stream.recording.title.preparing': 'Preparing screen recording...',
  'stream.recording.title.play': 'Play Screen Recording Video',
  'stream.recording.title.stepFailed': 'Video recording failed — Click to replay step-by-step screenshots',
  'stream.recording.title.steps': 'Play step-by-step screenshots replay',
  'stream.recording.title.failed': 'Screen recording generation failed',
  'stream.recording.title.default': 'Screen Recording',

  // Empty / loading states.
  'stream.loading.history': 'Loading run history...',
  'stream.empty.title': 'No Stream Activity Selected',
  'stream.empty.hint': 'Please select a session from the Task List on the right to view its real-time log payloads.',

  // Startup progress.
  'stream.startup.progress': 'Task startup progress',
  'stream.startup.waiting': 'Waiting {elapsed}',
  'stream.startup.waited': 'Waited {elapsed}',
  'stream.startup.deviceReady': 'Android device connected',
  'stream.startup.hierarchyReady': 'UI hierarchy service is ready',
  'stream.startup.environmentReady': 'Device environment is ready',
  'stream.startup.submitting': 'Submitting the task',

  // Phase header.
  'stream.phase.workedFor': 'Worked for {seconds}s',
  'stream.phase.checkedFor': 'Checked for {seconds}s',

  // Stream body labels.
  'stream.label.thought': 'Thought',
  'stream.label.work': 'Work',
  'stream.label.finding': 'finding',

  // Task report card.
  'stream.report.failed': 'Task Execution Failed',
  'stream.report.completed': 'Task Completed',
  'stream.report.summary': 'Summary:',
  'stream.report.findings': 'Report & Findings',
  'stream.report.finalState': 'Final Verified State',
  'stream.report.postVerification': 'Post Verification',
  'stream.report.taskReport': 'Task Report',
  'stream.report.viewInNotes': 'View in Notes',

  // Task statuses.
  'stream.status.idle': 'Idle',
  'stream.status.running': 'Running',
  'stream.status.paused': 'Paused',
  'stream.status.pending': 'Pending',
  'stream.status.completed': 'Completed',
  'stream.status.failed': 'Failed',
  'stream.status.cancelled': 'Cancelled',
  'stream.status.offline': 'Offline',

  // Action / tool detail labels.
  'stream.action.target': 'Target',
  'stream.action.coordinates': 'Coordinates',
  'stream.action.bounds': 'Target Bounds',
  'stream.action.class': 'Target Class',
  'stream.action.label': 'Action',
  'stream.action.pre': 'Pre-Action (Before)',
  'stream.action.post': 'Post-Action (After)',
  'stream.action.command': 'Command',
  'stream.action.cwd': 'Working Directory',
  'stream.action.cwdShort': 'Cwd',
  'stream.action.terminalId': 'Terminal ID',
  'stream.action.analysis': 'Analysis',
  'stream.action.details': 'Details',
  'stream.action.inputLabel.input': 'Input',
  'stream.action.inputLabel.inputText': 'Input Text',
  'stream.action.inputLabel.duration': 'Duration',
  'stream.action.inputLabel.direction': 'Direction',
  'stream.action.inputLabel.key': 'Key',

  // LLM retry / failure notes.
  'stream.llm.temporarilyUnavailable': 'LLM temporarily unavailable',
  'stream.llm.retryingIn': 'Retrying in {delay}…',
  'stream.llm.retryGuidance': 'Frequent retries may indicate a low API rate limit. Consider increasing the limit or reducing request concurrency.',
  'stream.llm.retrying': 'Retrying LLM request · Waited {waited}',
  'stream.llm.requestFailed': 'LLM Request Failed',
  'stream.llm.whatHappened': 'What happened:',
  'stream.llm.whatHappenedDetail': 'The AI request could not be completed after automatic retries.',
  'stream.llm.failureReason': 'Failure reason:',
  'stream.llm.waited': 'Waited:',
  'stream.llm.retryDetails': 'Retry details',
  'stream.llm.retryN': 'Retry {n}',
  'stream.llm.planned': 'Planned {delay}',
  'stream.llm.waitedDuration': 'Waited {duration}',
  'stream.llm.noDetails': 'The AI provider did not return error details after the request failed.',
  'stream.llm.continueTask': 'Continue task',
  'stream.llm.continueTitle': 'Continue the paused task',
  'stream.llm.pausedHint': 'Task paused · no steps are running',
  'stream.llm.resetDefault': 'A request error occurred during output generation, typically caused by lower API priority.',
  'stream.llm.resetDefaultWaiting': 'A request error occurred during output generation, typically caused by lower API priority. Retrying automatically...',

  // Video analysis tool.
  'stream.video.analyzing': 'Analyzing screen recording',
  'stream.video.label': 'Screen recording',
  'stream.video.segmentsSaved': '{done}/{total} segments saved',
  'stream.video.openAt': 'Open recording at {range}',

  // Backend switch note.
  'stream.backend.switched': 'UI hierarchy source changed',

  // Generic tools.
  'stream.tool.fallback': 'Tool',
  'stream.tool.viewNoteContent': 'Click to view note content',

  // Verifier / check lane.
  'stream.check.phase.final': 'Final check',
  'stream.check.phase.outcome': 'Result',
  'stream.check.phase.default': 'Check',
  'stream.check.method.assert': 'Test assertion',
  'stream.check.method.mustPass': 'Must pass',
  'stream.check.method.atEnd': 'at the end',
  'stream.check.verdict.passed': 'Passed',
  'stream.check.verdict.failed': 'Failed',
  'stream.check.verdict.inconclusive': 'Could not be confirmed',
  'stream.check.verdict.superseded': 'Superseded by a newer check',
  'stream.check.verdict.unchecked': 'Not checked',
  'stream.check.note.notFinished': 'Not finished yet: {text}',
  'stream.check.note.reverted': 'The step was sent back to be redone.',
  'stream.check.status.goalCompleted': 'Goal completed',
  'stream.check.status.blocked': 'Blocked',
  'stream.check.status.partiallyCompleted': 'Partially completed',
  'stream.check.status.checking': 'Checking…',
  'stream.check.status.superseded': 'Superseded',
  'stream.check.status.notChecked': 'Not checked',
  'stream.check.status.noVerdict': 'No verdict',
  'stream.check.status.failedCount': '{count} failed',
  'stream.check.status.inconclusive': 'Inconclusive',
  'stream.check.status.passed': 'Passed',
  'stream.check.status.done': 'Done',
  'stream.check.counts.passed': 'passed',
  'stream.check.counts.failed': 'failed',
  'stream.check.counts.inconclusive': 'inconclusive',
  'stream.check.counts.notChecked': 'not checked',
  'stream.check.tag.verify': 'verify',
  'stream.check.atEnd': '@end',

  // Token tooltip.
  'stream.token.tooltip': 'Consumed: {tokens} tokens',
  'stream.token.tooltipSplit': 'Consumed: {tokens} tokens ({input} in / {output} out)',

  // Image modal.
  'stream.image.closePreview': 'Close image preview',

  // Image alt text.
  'stream.alt.finalScreenshot': 'Final Screen Screenshot',
  'stream.alt.postScreenshot': 'Post Screenshot',
  'stream.alt.preActionScreenshot': 'Pre-Action Screenshot',
  'stream.alt.postActionScreenshot': 'Post-Action Screenshot',
  'stream.alt.zoomedScreenshot': 'Zoomed Screenshot',

  // Legacy agent stream card view.
  'stream.legacy.title': '👣 Real-time Agent Stream (Legacy Card View)',
  'stream.legacy.subtitle': 'Select a session to monitor raw agent activity',
  'stream.legacy.activeSession': 'Active Session:',
  'stream.legacy.selectSession': '-- Select a Session --',
  'stream.legacy.unnamedGoal': 'Unnamed Goal',
  'stream.legacy.emptyHint': 'Please select a running session from the dropdown above to view real-time log payloads.',
  'stream.legacy.summaryLabel': '💬 Message to User / Summary:',
  'stream.legacy.thinkingLabel': '🧠 Model Thinking Process (Click to expand)',
  'stream.legacy.planLabel': '📝 Raw Plan / Thoughts (Click to expand)',
  'stream.legacy.toolDetails': '🛠️ Tool Call Details (Click to expand)',
  'stream.legacy.execResult': '✓ Execution Result (Click to expand)',
  'stream.legacy.rawPayload': '📄 Raw Payload Data (Click to expand)'
};
