import { Component, model } from '@angular/core';

import { HealthStatus } from '../../models/telemetry.model';

@Component({
  selector: 'app-telemetry-filters',
  templateUrl: './telemetry-filters.html',
  styleUrl: './telemetry-filters.css',
})
export class TelemetryFilters {
  satellite = model('');
  health = model<HealthStatus | ''>('');

  setHealth(value: string) {
    this.health.set(value as HealthStatus | '');
  }

  clear() {
    this.satellite.set('');
    this.health.set('');
  }
}
