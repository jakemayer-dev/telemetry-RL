import { Component, inject, signal, viewChild } from '@angular/core';

import { TelemetryFilters } from '../../components/telemetry-filters/telemetry-filters';
import { TelemetryForm } from '../../components/telemetry-form/telemetry-form';
import { TelemetryList } from '../../components/telemetry-list/telemetry-list';
import { NewTelemetry, Telemetry } from '../../models/telemetry.model';
import { getErrorMessage } from '../../services/errors';
import { TelemetryStore } from '../../state/telemetry-store';

@Component({
  selector: 'app-telemetry-dashboard',
  imports: [TelemetryFilters, TelemetryForm, TelemetryList],
  templateUrl: './telemetry-dashboard.html',
  styleUrl: './telemetry-dashboard.css',
})
export class TelemetryDashboard {
  store = inject(TelemetryStore);
  form = viewChild.required(TelemetryForm);

  saving = signal(false);
  saveError = signal('');

  constructor() {
    this.store.load();
  }

  onSave(entry: NewTelemetry) {
    this.saving.set(true);
    this.saveError.set('');

    this.store.add(entry).subscribe({
      next: () => {
        this.saving.set(false);
        this.form().reset();
      },
      error: (err) => {
        this.saving.set(false);
        this.saveError.set(getErrorMessage(err));
      },
    });
  }

  onDelete(telemetry: Telemetry) {
    if (confirm('Delete this entry?')) {
      this.store.delete(telemetry.id);
    }
  }
}
