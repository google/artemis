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

import { ChangeDetectionStrategy, Component, EventEmitter, Input, Output } from '@angular/core';

/**
 * In-app confirmation modal.
 *
 * `window.confirm` is unavailable in the embedded webview, so destructive
 * actions must ask through DOM instead of the browser primitives.
 */
@Component({
  selector: 'app-confirm-dialog',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.Eager,
  template: `
    @if (open) {
      <div class="confirm-overlay" (click)="cancelled.emit()">
        <div class="confirm-panel" (click)="$event.stopPropagation()">
          <h4>{{ title }}</h4>
          <p>{{ message }}</p>
          <div class="confirm-actions">
            <button type="button" class="confirm-cancel" (click)="cancelled.emit()">
              {{ cancelLabel }}
            </button>
            <button type="button" class="confirm-ok" (click)="confirmed.emit()">
              {{ confirmLabel }}
            </button>
          </div>
        </div>
      </div>
    }
  `,
  styles: [
    `
      .confirm-overlay {
        position: fixed;
        inset: 0;
        background: rgba(15, 23, 42, 0.45);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 1200;
      }

      .confirm-panel {
        width: min(420px, calc(100vw - 48px));
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 24px 60px rgba(15, 23, 42, 0.25);
      }

      h4 {
        margin: 0 0 8px;
        font-size: 17px;
        color: #0f172a;
      }

      p {
        margin: 0;
        font-size: 14px;
        line-height: 1.6;
        color: #475569;
      }

      .confirm-actions {
        display: flex;
        justify-content: flex-end;
        gap: 10px;
        margin-top: 22px;
      }

      button {
        padding: 9px 18px;
        border-radius: 10px;
        font-size: 14px;
        cursor: pointer;
        border: 1px solid transparent;
      }

      .confirm-cancel {
        background: #f1f5f9;
        color: #334155;
      }

      .confirm-ok {
        background: #dc2626;
        color: #ffffff;
      }
    `
  ]
})
export class ConfirmDialogComponent {
  @Input() open = false;
  @Input() title = '';
  @Input() message = '';
  @Input() confirmLabel = '';
  @Input() cancelLabel = '';

  @Output() confirmed = new EventEmitter<void>();
  @Output() cancelled = new EventEmitter<void>();
}
