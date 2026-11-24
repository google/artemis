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

import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

import { I18nService } from '../../core/i18n/i18n.service';
import { APP_REGISTRY } from '../../core/data/smart-tasks.data';
import { ConfirmDialogComponent } from '../../components/confirm-dialog/confirm-dialog.component';

export type TriggerType = 'daily' | 'interval' | 'watch' | 'notification' | 'app_alive';

/** Shape returned by `GET /api/automations`. */
export interface Automation {
  automation_id: string;
  name: string;
  enabled: boolean;
  trigger_type: TriggerType;
  trigger_config: Record<string, any>;
  goal: string;
  profile: 'flash' | 'pro';
  device_serial: string | null;
  last_run_at: number | null;
  last_run_session_id: string | null;
  last_status: string | null;
  last_error: string | null;
  next_run_at: number | null;
  created_at: number | null;
  updated_at: number | null;
}

/** Flat editing model; converted to `trigger_config` on save. */
interface AutomationForm {
  automation_id: string | null;
  name: string;
  goal: string;
  profile: 'flash' | 'pro';
  device_serial: string;
  enabled: boolean;
  trigger_type: TriggerType;
  times: string[];
  weekdays: number[];
  minutes: number;
  probe: string;
  pattern: string;
  poll_seconds: number;
  cooldown_seconds: number;
  packages: string[];
  app_input: string;
  draft_only: boolean;
  keep_alive: boolean;
  keep_alive_interval: number;
  source: string;
}

@Component({
  selector: 'app-automations',
  standalone: true,
  imports: [FormsModule, ConfirmDialogComponent],
  templateUrl: './automations.component.html',
  styleUrl: './automations.component.scss',
  changeDetection: ChangeDetectionStrategy.Eager
})
export class AutomationsComponent implements OnInit {
  private http = inject(HttpClient);
  protected readonly i18n = inject(I18nService);

  public readonly automations = signal<Automation[]>([]);
  public readonly isLoading = signal<boolean>(true);
  public readonly loadError = signal<boolean>(false);
  public readonly actionMessage = signal<string | null>(null);
  public readonly busyId = signal<string | null>(null);

  public readonly showForm = signal<boolean>(false);
  public readonly isSaving = signal<boolean>(false);
  public readonly saveError = signal<string | null>(null);
  public form: AutomationForm = this.blankForm();

  public readonly probes: readonly string[] = [
    'foreground',
    'alarms',
    'battery',
    'packages'
  ];
  public readonly weekdays: readonly number[] = [1, 2, 3, 4, 5, 6, 7];

  public readonly devices = signal<Array<{ serial: string; model: string | null }>>([]);
  public readonly installedApps = signal<string[]>([]);
  public readonly thirdParty = signal<Set<string>>(new Set());
  /** User-supplied display names, keyed by package. */
  public readonly customLabels = signal<Record<string, string>>({});
  public readonly renameTarget = signal<string | null>(null);
  public readonly confirmDelete = signal<Automation | null>(null);
  public readonly launchMessage = signal<string | null>(null);
  public renameValue = '';

  /**
   * Every installed package, ordered so named apps come first, then
   * third-party, then system components. Sorting lives in a computed so the
   * 300+ package list is not re-sorted on every change detection pass.
   */
  public readonly sortedApps = computed<string[]>(() => {
    const third = this.thirdParty();
    const labels = this.customLabels();
    this.i18n.lang();
    const score = (pkg: string): number => {
      const named =
        Boolean(labels[pkg]) ||
        this.i18n.has(`tasks.app.${pkg}`) ||
        Boolean(APP_REGISTRY[pkg]);
      return (named ? 0 : 2) + (third.has(pkg) ? 0 : 1);
    };
    return [...this.installedApps()].sort((a, b) => {
      const diff = score(a) - score(b);
      return diff !== 0 ? diff : this.packageLabel(a).localeCompare(this.packageLabel(b));
    });
  });

  ngOnInit(): void {
    this.load();
    this.loadDevices();
    this.loadApps();
  }

  private loadDevices(): void {
    this.http
      .get<{ devices: Array<{ serial: string; model: string | null; state: string }> }>(
        '/api/devices'
      )
      .subscribe({
        next: (res) =>
          this.devices.set(
            (res?.devices ?? [])
              .filter((d) => d.state === 'device')
              .map((d) => ({ serial: d.serial, model: d.model }))
          ),
        error: () => undefined
      });
  }

  public loadApps(refresh = false): void {
    this.http
      .get<{
        apps: string[];
        third_party: string[];
        labels: Record<string, string>;
      }>('/api/apps', refresh ? { params: { refresh: 'true' } } : {})
      .subscribe({
        next: (res) => {
          this.installedApps.set(res?.apps ?? []);
          this.thirdParty.set(new Set(res?.third_party ?? []));
          this.customLabels.set(res?.labels ?? {});
        },
        error: () => undefined
      });
  }

  public load(): void {
    this.isLoading.set(true);
    this.loadError.set(false);
    this.http.get<{ automations: Automation[] }>('/api/automations').subscribe({
      next: (res) => {
        this.automations.set(res?.automations ?? []);
        this.isLoading.set(false);
      },
      error: (err) => {
        console.error('Failed to load automations:', err);
        this.loadError.set(true);
        this.isLoading.set(false);
      }
    });
  }

  // --- Form lifecycle ------------------------------------------------------

  public openCreate(): void {
    this.form = this.blankForm();
    this.saveError.set(null);
    this.showForm.set(true);
  }

  public openEdit(automation: Automation): void {
    const config = automation.trigger_config || {};
    this.form = {
      automation_id: automation.automation_id,
      name: automation.name,
      goal: automation.goal,
      profile: automation.profile,
      device_serial: automation.device_serial ?? '',
      enabled: automation.enabled,
      trigger_type: automation.trigger_type,
      times: Array.isArray(config['times']) && config['times'].length ? [...config['times']] : ['03:00'],
      weekdays: Array.isArray(config['weekdays']) ? [...config['weekdays']] : [],
      minutes: Number(config['minutes'] ?? 30),
      probe: String(config['probe'] ?? 'notifications'),
      pattern: String(config['pattern'] ?? ''),
      poll_seconds: Number(config['poll_seconds'] ?? 60),
      cooldown_seconds: Number(config['cooldown_seconds'] ?? 60),
      packages: Array.isArray(config['packages']) ? [...config['packages']] : [],
      app_input: '',
      draft_only: config['draft_only'] !== false,
      keep_alive: config['keep_alive'] === true,
      keep_alive_interval: Number(config['keep_alive_interval_seconds'] ?? 60),
      source:
        automation.trigger_type === 'watch'
          ? String(config['probe'] ?? 'foreground')
          : 'notification'
    };
    this.saveError.set(null);
    this.showForm.set(true);
  }

  public closeForm(): void {
    this.showForm.set(false);
    this.saveError.set(null);
  }

  public setTriggerType(type: TriggerType): void {
    this.form.trigger_type = type;
  }

  /** Probe watch and notification are one "monitor" surface in the UI. */
  public isMonitor(): boolean {
    return this.form.trigger_type === 'watch' || this.form.trigger_type === 'notification';
  }

  public setMonitor(): void {
    if (this.isMonitor()) {
      return;
    }
    this.form.trigger_type = this.form.source === 'notification' ? 'notification' : 'watch';
  }

  public setSource(source: string): void {
    this.form.source = source;
    this.form.trigger_type = source === 'notification' ? 'notification' : 'watch';
  }

  private resolveTriggerType(): TriggerType {
    if (this.form.trigger_type === 'daily' || this.form.trigger_type === 'interval') {
      return this.form.trigger_type;
    }
    return this.form.source === 'notification' ? 'notification' : 'watch';
  }

  public addTime(): void {
    this.form.times = [...this.form.times, '12:00'];
  }

  public removeTime(index: number): void {
    if (this.form.times.length <= 1) {
      return;
    }
    this.form.times = this.form.times.filter((_, i) => i !== index);
  }

  public isWeekdaySelected(day: number): boolean {
    return this.form.weekdays.includes(day);
  }

  public toggleWeekday(day: number): void {
    this.form.weekdays = this.isWeekdaySelected(day)
      ? this.form.weekdays.filter((d) => d !== day)
      : [...this.form.weekdays, day].sort((a, b) => a - b);
  }

  // --- App picker ----------------------------------------------------------

  public isPackageSelected(pkg: string): boolean {
    return this.form.packages.includes(pkg);
  }

  public addPackage(pkg: string): void {
    const value = pkg.trim();
    if (!value || this.isPackageSelected(value)) {
      return;
    }
    this.form.packages = [...this.form.packages, value];
  }

  public removePackage(pkg: string): void {
    this.form.packages = this.form.packages.filter((p) => p !== pkg);
  }

  public addPackageFromInput(): void {
    const raw = (this.form.app_input || '').trim();
    if (!raw) {
      return;
    }
    const matches = this.searchCandidates();
    // A name query that resolves to exactly one installed app is the common
    // case; anything else is treated as a literal package name.
    this.addPackage(matches.length === 1 ? matches[0] : raw);
    this.form.app_input = '';
  }

  /** Installed candidates matching the free-text query by name or package. */
  public searchCandidates(): string[] {
    const query = (this.form.app_input || '').trim().toLowerCase();
    if (!query) {
      return this.suggestedApps();
    }
    return this.sortedApps()
      .filter((pkg) => {
        if (this.isPackageSelected(pkg)) {
          return false;
        }
        const label = this.packageLabel(pkg).toLowerCase();
        return label.includes(query) || pkg.toLowerCase().includes(query);
      })
      .slice(0, 30);
  }

  /** One-line explanation of what the selected data source actually watches. */
  public sourceHint(): string {
    const key = `automations.sourceHint.${this.form.source}`;
    return this.i18n.has(key) ? this.i18n.t(key) : '';
  }

  /** Suggested apps before the user types: named ones first, then the rest. */
  public suggestedApps(): string[] {
    return this.sortedApps()
      .filter((pkg) => !this.isPackageSelected(pkg))
      .slice(0, 80);
  }

  public packageLabel(pkg: string): string {
    const custom = this.customLabels()[pkg];
    if (custom) {
      return custom;
    }
    const key = `tasks.app.${pkg}`;
    if (this.i18n.has(key)) {
      return this.i18n.t(key);
    }
    return APP_REGISTRY[pkg]?.name ?? pkg;
  }

  /** Open the rename dialog for one package. */
  public openRename(pkg: string): void {
    this.renameTarget.set(pkg);
    this.renameValue = this.customLabels()[pkg] ?? this.packageLabel(pkg);
  }

  public closeRename(): void {
    this.renameTarget.set(null);
    this.renameValue = '';
  }

  /** Save the dialog's name; an empty value restores the default. */
  public saveRename(): void {
    const pkg = this.renameTarget();
    if (!pkg) {
      return;
    }
    const label = this.renameValue.trim();
    this.http.put(`/api/apps/labels/${encodeURIComponent(pkg)}`, { label }).subscribe({
      next: () => {
        const nextLabels = { ...this.customLabels() };
        if (label) {
          nextLabels[pkg] = label;
        } else {
          delete nextLabels[pkg];
        }
        this.customLabels.set(nextLabels);
        this.closeRename();
      },
      error: (err) => console.error('Failed to save app label:', err)
    });
  }

  /** Bring the app to the foreground so the user can see which one it is. */
  public launchApp(pkg: string): void {
    this.launchMessage.set(null);
    this.http.post(`/api/apps/${encodeURIComponent(pkg)}/launch`, {}).subscribe({
      next: () =>
        this.launchMessage.set(
          this.i18n.t('automations.form.launchOk', { app: this.packageLabel(pkg) })
        ),
      error: () =>
        this.launchMessage.set(
          this.i18n.t('automations.form.launchFailed', { app: this.packageLabel(pkg) })
        )
    });
  }

  public appListLabel(packages: string[] | undefined): string {
    if (!packages || packages.length === 0) {
      return this.i18n.t('automations.apps.all');
    }
    const sep = this.i18n.lang() === 'zh' ? '、' : ', ';
    return packages.map((pkg) => this.packageLabel(pkg)).join(sep);
  }

  public save(): void {
    this.saveError.set(null);
    if (!this.form.goal.trim()) {
      this.saveError.set(this.i18n.t('automations.error.save'));
      return;
    }
    const payload = this.buildPayload();
    if (payload === null) {
      return;
    }
    this.isSaving.set(true);
    const request = this.form.automation_id
      ? this.http.put<Automation>(`/api/automations/${this.form.automation_id}`, payload)
      : this.http.post<Automation>('/api/automations', payload);
    request.subscribe({
      next: () => {
        this.isSaving.set(false);
        this.showForm.set(false);
        this.load();
      },
      error: (err) => {
        console.error('Failed to save automation:', err);
        this.isSaving.set(false);
        this.saveError.set(this.i18n.t('automations.error.save'));
      }
    });
  }

  private buildPayload(): Record<string, unknown> | null {
    const triggerConfig = this.buildTriggerConfig();
    if (triggerConfig === null) {
      return null;
    }
    return {
      name: this.form.name.trim(),
      goal: this.form.goal.trim(),
      profile: this.form.profile,
      device_serial: this.form.device_serial.trim() || null,
      enabled: this.form.enabled,
      trigger_type: this.resolveTriggerType(),
      trigger_config: triggerConfig
    };
  }

  private buildTriggerConfig(): Record<string, unknown> | null {
    if (this.form.trigger_type === 'daily') {
      const times = this.form.times
        .map((t) => t.trim())
        .filter((t) => /^([01]?\d|2[0-3]):[0-5]\d$/.test(t));
      if (times.length === 0) {
        this.saveError.set(this.i18n.t('automations.error.invalidTime'));
        return null;
      }
      return { times, weekdays: this.form.weekdays };
    }
    if (this.form.trigger_type === 'interval') {
      return { minutes: Math.max(1, Number(this.form.minutes) || 1) };
    }
    if (this.form.trigger_type === 'notification') {
      return {
        packages: [...this.form.packages],
        pattern: (this.form.pattern || '').trim(),
        cooldown_seconds: Math.max(0, Number(this.form.cooldown_seconds) || 0),
        draft_only: this.form.draft_only,
        keep_alive: this.form.keep_alive,
        keep_alive_interval_seconds: Math.max(
          30,
          Number(this.form.keep_alive_interval) || 60
        )
      };
    }
    return {
      probe: this.form.source,
      params: {},
      pattern: this.form.pattern,
      poll_seconds: Math.max(5, Number(this.form.poll_seconds) || 60),
      cooldown_seconds: Math.max(0, Number(this.form.cooldown_seconds) || 0)
    };
  }

  // --- Row actions ---------------------------------------------------------

  public toggleEnabled(automation: Automation): void {
    this.busyId.set(automation.automation_id);
    this.http
      .put<Automation>(`/api/automations/${automation.automation_id}`, { enabled: !automation.enabled })
      .subscribe({
        next: () => {
          this.busyId.set(null);
          this.load();
        },
        error: (err) => {
          console.error('Failed to toggle automation:', err);
          this.busyId.set(null);
        }
      });
  }

  public remove(automation: Automation): void {
    this.confirmDelete.set(automation);
  }

  /** Runs after the confirmation dialog is accepted. */
  public performRemove(): void {
    const automation = this.confirmDelete();
    this.confirmDelete.set(null);
    if (!automation) {
      return;
    }
    this.busyId.set(automation.automation_id);
    this.http.delete(`/api/automations/${automation.automation_id}`).subscribe({
      next: () => {
        this.busyId.set(null);
        this.load();
      },
      error: (err) => {
        console.error('Failed to delete automation:', err);
        this.busyId.set(null);
      }
    });
  }

  public runNow(automation: Automation): void {
    this.busyId.set(automation.automation_id);
    this.actionMessage.set(null);
    this.http
      .post<{ session_id: string }>(`/api/automations/${automation.automation_id}/run-now`, {})
      .subscribe({
        next: (res) => {
          this.busyId.set(null);
          const id = res?.session_id || '-';
          this.actionMessage.set(this.i18n.t('automations.runQueued', { id }));
          this.load();
        },
        error: (err) => {
          console.error('Failed to run automation:', err);
          this.busyId.set(null);
        }
      });
  }

  // --- Display helpers -----------------------------------------------------

  /** Human summary, e.g. "Mon, Wed at 03:00" or "Every 30 min". */
  public triggerSummary(automation: Automation): string {
    const config = automation.trigger_config || {};
    if (automation.trigger_type === 'interval') {
      return this.i18n.t('automations.summary.interval', { minutes: Number(config['minutes'] ?? 0) });
    }
    if (automation.trigger_type === 'watch') {
      return this.i18n.t('automations.summary.watch', {
        probe: this.probeLabel(String(config['probe'] ?? '')),
        seconds: Number(config['poll_seconds'] ?? 0)
      });
    }
    if (automation.trigger_type === 'notification') {
      return this.i18n.t('automations.summary.notification', {
        apps: this.appListLabel(config['packages'] as string[] | undefined),
        seconds: Number(config['cooldown_seconds'] ?? 0)
      });
    }
    if (automation.trigger_type === 'app_alive') {
      return this.i18n.t('automations.summary.appAlive', {
        apps: this.appListLabel(config['packages'] as string[] | undefined),
        seconds: Number(config['interval_seconds'] ?? 0)
      });
    }
    const times = (config['times'] as string[] | undefined) ?? [];
    const days = (config['weekdays'] as number[] | undefined) ?? [];
    const timesText = times.join(' / ');
    if (!days.length) {
      return this.i18n.t('automations.summary.dailyEvery', { times: timesText });
    }
    const daysText = days.map((d) => this.i18n.t(`automations.weekday.${d}`)).join('、');
    return this.i18n.t('automations.summary.dailyWeekdays', { days: daysText, times: timesText });
  }

  public probeLabel(probe: string): string {
    const key = `automations.probe.${probe}`;
    return this.i18n.has(key) ? this.i18n.t(key) : probe;
  }

  public statusLabel(automation: Automation): string {
    if (!automation.last_status) {
      return this.i18n.t('automations.never');
    }
    const key = `automations.status.${automation.last_status}`;
    return this.i18n.has(key) ? this.i18n.t(key) : automation.last_status;
  }

  public formatTime(ts: number | null): string {
    if (!ts) {
      return '—';
    }
    const locale = this.i18n.lang() === 'zh' ? 'zh-CN' : 'en-US';
    return new Date(ts * 1000).toLocaleString(locale, {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  private blankForm(): AutomationForm {
    return {
      automation_id: null,
      name: '',
      goal: '',
      profile: 'flash',
      device_serial: '',
      enabled: true,
      trigger_type: 'daily',
      times: ['03:00'],
      weekdays: [],
      minutes: 30,
      probe: 'notifications',
      pattern: '',
      poll_seconds: 60,
      cooldown_seconds: 60,
      packages: [],
      app_input: '',
      draft_only: true,
      keep_alive: false,
      keep_alive_interval: 60,
      source: 'notification'
    };
  }
}
