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

import {
  ChangeDetectionStrategy,
  Component,
  OnDestroy,
  OnInit,
  computed,
  inject,
  signal
} from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

import { I18nService } from '../../core/i18n/i18n.service';
import { APP_REGISTRY } from '../../core/data/smart-tasks.data';
import { ConfirmDialogComponent } from '../../components/confirm-dialog/confirm-dialog.component';

type NotificationState = 'pending' | 'dispatched' | 'baseline' | 'expired';
type ViewMode = 'session' | 'app' | 'rule' | 'time';

interface DeviceNotification {
  fingerprint: string;
  device_serial: string | null;
  package: string;
  title: string;
  text: string;
  captured_at: number;
  is_group_summary: boolean;
  state: NotificationState;
  session_id: string | null;
  automation_id: string | null;
  automation_name: string;
}

interface NotifGroup {
  key: string;
  label: string;
  sublabel: string;
  items: DeviceNotification[];
  latest: number;
  pending: number;
}

const REFRESH_MS = 10000;

@Component({
  selector: 'app-notifications',
  standalone: true,
  imports: [FormsModule, ConfirmDialogComponent],
  templateUrl: './notifications.component.html',
  styleUrl: './notifications.component.scss',
  changeDetection: ChangeDetectionStrategy.Eager
})
export class NotificationsComponent implements OnInit, OnDestroy {
  private readonly http = inject(HttpClient);
  protected readonly i18n = inject(I18nService);

  public readonly items = signal<DeviceNotification[]>([]);
  public readonly isLoading = signal<boolean>(true);
  public readonly loadError = signal<boolean>(false);
  public readonly actionMessage = signal<string | null>(null);
  public readonly confirmClearOpen = signal<boolean>(false);

  public readonly viewMode = signal<ViewMode>('session');
  public readonly appFilter = signal<string>('');
  public readonly ruleFilter = signal<string>('');
  public readonly stateFilter = signal<string>('');

  public readonly packages = signal<Array<{ package: string; total: number }>>([]);
  public readonly rules = signal<Array<{ id: string; name: string }>>([]);

  private readonly collapsed = signal<Set<string>>(new Set());
  private timer: ReturnType<typeof setInterval> | null = null;

  /** Notifications grouped by conversation, app, rule or day. */
  public readonly groups = computed<NotifGroup[]>(() => {
    const mode = this.viewMode();
    const map = new Map<string, NotifGroup>();
    for (const item of this.items()) {
      const key = this.groupKey(item, mode);
      let group = map.get(key);
      if (!group) {
        group = { key, label: '', sublabel: '', items: [], latest: 0, pending: 0 };
        map.set(key, group);
      }
      group.items.push(item);
      group.latest = Math.max(group.latest, item.captured_at);
      if (item.state === 'pending') {
        group.pending += 1;
      }
    }
    for (const group of map.values()) {
      const labels = this.groupLabels(group, mode);
      group.label = labels[0];
      group.sublabel = labels[1];
    }
    return [...map.values()].sort((a, b) => b.latest - a.latest);
  });

  ngOnInit(): void {
    this.loadFilters();
    this.load();
    this.timer = setInterval(() => this.load(true), REFRESH_MS);
  }

  ngOnDestroy(): void {
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  }

  private loadFilters(): void {
    this.http
      .get<{ packages: Array<{ package: string; total: number }> }>(
        '/api/notifications/packages?limit=200'
      )
      .subscribe({ next: (res) => this.packages.set(res?.packages ?? []) });
    this.http
      .get<{ automations: Array<{ automation_id: string; name: string }> }>('/api/automations')
      .subscribe({
        next: (res) =>
          this.rules.set(
            (res?.automations ?? []).map((a) => ({
              id: a.automation_id,
              name: a.name || a.automation_id
            }))
          )
      });
  }

  public load(silent = false): void {
    if (!silent) {
      this.isLoading.set(true);
    }
    this.loadError.set(false);
    let params = new HttpParams().set('limit', '300');
    if (this.appFilter()) {
      params = params.set('package', this.appFilter());
    }
    if (this.ruleFilter()) {
      params = params.set('automation_id', this.ruleFilter());
    }
    if (this.stateFilter()) {
      params = params.set('state', this.stateFilter());
    }
    this.http
      .get<{ notifications: DeviceNotification[] }>('/api/notifications', { params })
      .subscribe({
        next: (res) => {
          this.items.set(res?.notifications ?? []);
          this.isLoading.set(false);
        },
        error: (err) => {
          console.error('Failed to load notifications:', err);
          this.loadError.set(true);
          this.isLoading.set(false);
        }
      });
  }

  public clearAll(): void {
    this.confirmClearOpen.set(true);
  }

  public performClear(): void {
    this.confirmClearOpen.set(false);
    this.http.delete<{ deleted: number }>('/api/notifications').subscribe({
      next: (res) => {
        this.actionMessage.set(
          this.i18n.t('notifications.cleared', { count: res?.deleted ?? 0 })
        );
        this.items.set([]);
        this.loadFilters();
      },
      error: (err) => console.error('Failed to clear notifications:', err)
    });
  }

  public setView(mode: ViewMode): void {
    this.viewMode.set(mode);
  }

  public setAppFilter(value: string): void {
    this.appFilter.set(value);
    this.load();
  }

  public setRuleFilter(value: string): void {
    this.ruleFilter.set(value);
    this.load();
  }

  public setStateFilter(value: string): void {
    this.stateFilter.set(value);
    this.load();
  }

  public isCollapsed(key: string): boolean {
    return this.collapsed().has(key);
  }

  public toggleGroup(key: string): void {
    const next = new Set(this.collapsed());
    if (next.has(key)) {
      next.delete(key);
    } else {
      next.add(key);
    }
    this.collapsed.set(next);
  }

  private groupKey(item: DeviceNotification, mode: ViewMode): string {
    if (mode === 'app') {
      return `app:${item.package}`;
    }
    if (mode === 'rule') {
      return `rule:${item.automation_id ?? 'none'}`;
    }
    if (mode === 'time') {
      const d = new Date(item.captured_at * 1000);
      return `day:${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`;
    }
    return `sess:${item.package}|${item.title}`;
  }

  private groupLabels(group: NotifGroup, mode: ViewMode): [string, string] {
    const first = group.items[0];
    const count = this.i18n.t('notifications.group.count', { count: group.items.length });
    if (mode === 'app') {
      return [this.packageLabel(first.package), count];
    }
    if (mode === 'rule') {
      const name = first.automation_name || this.i18n.t('notifications.unmatchedRule');
      return [name, count];
    }
    if (mode === 'time') {
      const d = new Date(first.captured_at * 1000);
      const locale = this.i18n.lang() === 'zh' ? 'zh-CN' : 'en-US';
      return [d.toLocaleDateString(locale), count];
    }
    const conversation = first.title || this.i18n.t('notifications.noTitle');
    return [conversation, `${this.packageLabel(first.package)} · ${count}`];
  }

  public packageLabel(pkg: string): string {
    if (!pkg) {
      return this.i18n.t('notifications.packageUnknown');
    }
    const key = `tasks.app.${pkg}`;
    if (this.i18n.has(key)) {
      return this.i18n.t(key);
    }
    return APP_REGISTRY[pkg]?.name ?? pkg;
  }

  public stateLabel(state: NotificationState): string {
    const key = `notifications.state.${state}`;
    return this.i18n.has(key) ? this.i18n.t(key) : state;
  }

  public formatTime(ts: number): string {
    const locale = this.i18n.lang() === 'zh' ? 'zh-CN' : 'en-US';
    return new Date(ts * 1000).toLocaleString(locale, {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  }
}
