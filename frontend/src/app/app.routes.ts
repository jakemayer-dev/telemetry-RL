import { Routes } from '@angular/router';

import { TelemetryDashboard } from './features/telemetry/pages/telemetry-dashboard/telemetry-dashboard';

export const routes: Routes = [
  { path: '', component: TelemetryDashboard },
  { path: '**', redirectTo: '' },
];
