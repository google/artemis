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

import { Component, ChangeDetectionStrategy, inject } from '@angular/core';

import { RouterLink, RouterLinkActive } from '@angular/router';

import { I18nService } from '../../core/i18n/i18n.service';

@Component({
  selector: 'app-nav-switcher',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  template: `
    <nav class="floating-nav-switcher" [attr.aria-label]="i18n.t('nav.aria')">
      <a
        routerLink="/"
        routerLinkActive="active"
        [routerLinkActiveOptions]="{exact: true}"
        class="nav-tab-btn"
        [title]="i18n.t('nav.home.title')"
      >
        <span class="material-symbols-outlined tab-icon">add_task</span>
        <span class="tab-label">{{ i18n.t('nav.home.label') }}</span>
      </a>
      <a
        routerLink="/workspace"
        routerLinkActive="active"
        class="nav-tab-btn"
        [title]="i18n.t('nav.workspace.title')"
      >
        <span class="material-symbols-outlined tab-icon">space_dashboard</span>
        <span class="tab-label">{{ i18n.t('nav.workspace.label') }}</span>
      </a>
      <a
        routerLink="/automations"
        routerLinkActive="active"
        class="nav-tab-btn"
        [title]="i18n.t('nav.automations.title')"
      >
        <span class="material-symbols-outlined tab-icon">schedule</span>
        <span class="tab-label">{{ i18n.t('nav.automations.label') }}</span>
      </a>
      <a
        routerLink="/notifications"
        routerLinkActive="active"
        class="nav-tab-btn"
        [title]="i18n.t('nav.notifications.title')"
      >
        <span class="material-symbols-outlined tab-icon">notifications</span>
        <span class="tab-label">{{ i18n.t('nav.notifications.label') }}</span>
      </a>
    </nav>
  `,
  changeDetection: ChangeDetectionStrategy.Eager,
  styleUrls: ['./nav-switcher.component.scss']
})
export class NavSwitcherComponent {
  protected readonly i18n = inject(I18nService);
}
