import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';

import { NewTelemetry, Telemetry } from '../models/telemetry.model';

@Service()
export class TelemetryApi {
  private http = inject(HttpClient);
  private baseUrl = 'http://localhost:8000/telemetry';

  list() {
    return this.http.get<Telemetry[]>(this.baseUrl);
  }

  create(telemetry: NewTelemetry) {
    return this.http.post<Telemetry>(this.baseUrl, telemetry);
  }

  delete(id: string) {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }
}
