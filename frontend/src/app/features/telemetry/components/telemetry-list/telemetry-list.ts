import { DatePipe, DecimalPipe, TitleCasePipe } from '@angular/common';
import { Component, computed, input, output, signal } from '@angular/core';

import { Telemetry } from '../../models/telemetry.model';

type SortField = 'satelliteId' | 'timestamp' | 'altitude' | 'velocity';

@Component({
  selector: 'app-telemetry-list',
  imports: [DatePipe, DecimalPipe, TitleCasePipe],
  templateUrl: './telemetry-list.html',
  styleUrl: './telemetry-list.css',
})
export class TelemetryList {
  listTelemetry = input.required<Telemetry[]>();
  deleteTelemetry = output<Telemetry>();

  sortField = signal<SortField>('timestamp');
  sortAsc = signal(false);

  sorted = computed(() => {
    const field = this.sortField();
    const dir = this.sortAsc() ? 1 : -1;

    // timestamps are ISO strings in UTC so comparing them as strings works
    return [...this.listTelemetry()].sort((a, b) => {
      if (a[field] < b[field]) return -dir;
      if (a[field] > b[field]) return dir;
      return 0;
    });
  });

  sortBy(field: SortField) {
    if (this.sortField() === field) {
      this.sortAsc.set(!this.sortAsc());
    } else {
      this.sortField.set(field);
      this.sortAsc.set(field === 'satelliteId');
    }
  }

  arrow(field: SortField) {
    if (this.sortField() !== field) return '';
    return this.sortAsc() ? '▲' : '▼';
  }
}
