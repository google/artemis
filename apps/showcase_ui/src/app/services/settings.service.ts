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

import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { catchError, map, tap } from 'rxjs/operators';

/**
 * Persisted console preferences.
 *
 * The daemon owns the single source of truth in the `app_settings` table, so
 * every surface reads and writes the same store instead of keeping its own
 * copy in localStorage.
 */
@Injectable({
  providedIn: 'root'
})
export class SettingsService {
  private http = inject(HttpClient);

  private readonly values = signal<Record<string, unknown>>({});
  public readonly settings = this.values.asReadonly();

  /** 'idle' | 'saving' | 'saved' | 'error' — drives the console "saved" hint. */
  private readonly saveStatus = signal<'idle' | 'saving' | 'saved' | 'error'>('idle');
  public readonly saveState = this.saveStatus.asReadonly();

  private pending: Record<string, unknown> = {};
  private flushTimer: ReturnType<typeof setTimeout> | null = null;
  private resetTimer: ReturnType<typeof setTimeout> | null = null;

  /** Load all persisted settings once; safe to call again to refresh. */
  public load(): Observable<Record<string, unknown>> {
    return this.http.get<{ settings: Record<string, unknown> }>('/api/system/settings').pipe(
      map((res) => res?.settings ?? {}),
      tap((settings) => this.values.set(settings)),
      catchError((err) => {
        console.error('Failed to load settings:', err);
        return of({});
      })
    );
  }

  /** Read one setting with a fallback when it was never stored. */
  public get<T>(key: string, fallback: T): T {
    const value = this.values()[key];
    return value === undefined || value === null ? fallback : (value as T);
  }

  /**
   * Merge a patch into the store and persist it. Rapid successive calls (e.g.
   * typing in a text field) are coalesced into a single PUT.
   */
  public setMany(patch: Record<string, unknown>): void {
    this.values.update((current) => ({ ...current, ...patch }));
    Object.assign(this.pending, patch);
    this.saveStatus.set('saving');
    if (this.flushTimer !== null) {
      clearTimeout(this.flushTimer);
    }
    this.flushTimer = setTimeout(() => this.flush(), 400);
  }

  private flush(): void {
    this.flushTimer = null;
    const patch = this.pending;
    this.pending = {};
    if (Object.keys(patch).length === 0) {
      return;
    }
    this.http.put<{ settings: Record<string, unknown> }>('/api/system/settings', patch).subscribe({
      next: (res) => {
        if (res?.settings) {
          this.values.set(res.settings);
        }
        this.markSaved();
      },
      error: (err) => {
        console.error('Failed to save settings:', err);
        this.saveStatus.set('error');
      }
    });
  }

  /** Show 'saved' briefly, then fall back to 'idle' so the hint fades out. */
  private markSaved(): void {
    this.saveStatus.set('saved');
    if (this.resetTimer !== null) {
      clearTimeout(this.resetTimer);
    }
    this.resetTimer = setTimeout(() => this.saveStatus.set('idle'), 2000);
  }
}
