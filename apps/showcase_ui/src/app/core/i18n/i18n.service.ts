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

import { Injectable, computed, signal } from '@angular/core';

import { AppLang, MessageDict } from './i18n.types';
import { ZH } from './locales/zh';
import { EN } from './locales/en';

const DICTS: Record<AppLang, MessageDict> = { zh: ZH, en: EN };

const STORAGE_KEY = 'artemis.lang';
const DEFAULT_LANG: AppLang = 'zh';

/**
 * Minimal runtime i18n layer.
 *
 * Usage inside a component:
 *   protected readonly i18n = inject(I18nService);
 *   template: {{ i18n.t('nav.home.label') }}
 *
 * Reading `lang` (through `t()`) subscribes the template to language changes,
 * so it works under OnPush change detection.
 */
@Injectable({ providedIn: 'root' })
export class I18nService {
  public readonly lang = signal<AppLang>(this.resolveInitialLang());
  public readonly isZh = computed(() => this.lang() === 'zh');

  /** Translate a key. Falls back to English, then to the key itself. */
  public t(key: string, params?: Record<string, unknown>): string {
    const raw = DICTS[this.lang()][key] ?? EN[key] ?? key;
    if (!params) {
      return raw;
    }
    return raw.replace(/\{(\w+)\}/g, (_match, name: string) => {
      if (!(name in params)) {
        return `{${name}}`;
      }
      const value = params[name];
      return value === null || value === undefined ? '' : String(value);
    });
  }

  /** Whether an explicit message exists for `key` (current language or English). */
  public has(key: string): boolean {
    return key in DICTS[this.lang()] || key in EN;
  }

  public setLang(lang: AppLang): void {
    this.lang.set(lang);
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch {
      // localStorage may be unavailable (private mode); language stays in memory.
    }
  }

  public toggleLang(): void {
    this.setLang(this.lang() === 'zh' ? 'en' : 'zh');
  }

  private resolveInitialLang(): AppLang {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored === 'zh' || stored === 'en') {
        return stored;
      }
    } catch {
      // ignore
    }
    return DEFAULT_LANG;
  }
}
