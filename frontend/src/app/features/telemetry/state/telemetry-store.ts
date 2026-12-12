import { computed, inject, Service, signal } from '@angular/core';
import { tap } from 'rxjs';

import { HealthStatus, NewTelemetry, Telemetry } from '../models/telemetry.model';
import { getErrorMessage } from '../services/errors';
import { TelemetryApi } from '../services/telemetry-api';

@Service()
export class TelemetryStore {
  private api = inject(TelemetryApi);

  readonly entries = signal<Telemetry[]>([]);
  readonly loading = signal(false);
  readonly error = signal('');

  readonly satelliteFilter = signal('');
  readonly healthFilter = signal<HealthStatus | ''>('');

  // filtering is done client side since we already have the full list
  readonly filtered = computed(() => {
    const search = this.satelliteFilter().toLowerCase();
    const health = this.healthFilter();

    return this.entries().filter((t) => {
      if (search && !t.satelliteId.toLowerCase().includes(search)) return false;
      if (health && t.healthStatus !== health) return false;
      return true;
    });
  });

  load() {
    this.loading.set(true);
    this.error.set('');
    this.api.list().subscribe({
      next: (data) => {
        this.entries.set(data);
        this.loading.set(false);
      },
      error: (err) => {
        this.error.set(getErrorMessage(err));
        this.loading.set(false);
      },
    });
  }

  add(entry: NewTelemetry) {
    return this.api.create(entry).pipe(tap(() => this.load()));
  }

  delete(id: string) {
    this.api.delete(id).subscribe({
      next: () => this.entries.update((list) => list.filter((t) => t.id !== id)),
      error: (err) => this.error.set(getErrorMessage(err)),
    });
  }
}
