import { Component, inject, input, output } from '@angular/core';
import { AbstractControl, FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { HealthStatus, NewTelemetry } from '../../models/telemetry.model';

function positive(control: AbstractControl) {
  return control.value > 0 ? null : { positive: true };
}

function currentTime() {
  // datetime-local needs local time in YYYY-MM-DDTHH:mm format
  const d = new Date();
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
}

@Component({
  selector: 'app-telemetry-form',
  imports: [ReactiveFormsModule],
  templateUrl: './telemetry-form.html',
  styleUrl: './telemetry-form.css',
})
export class TelemetryForm {
  private fb = inject(FormBuilder);

  saving = input(false);
  serverError = input('');
  save = output<NewTelemetry>();

  form = this.fb.nonNullable.group({
    satelliteId: ['', [Validators.required, Validators.pattern(/\S/)]],
    timestamp: [currentTime(), Validators.required],
    altitude: [0, [Validators.required, positive]],
    velocity: [0, [Validators.required, positive]],
    healthStatus: ['healthy' as HealthStatus],
  });

  hasError(field: keyof typeof this.form.controls) {
    const control = this.form.controls[field];
    return control.invalid && control.touched;
  }

  submit() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const value = this.form.getRawValue();
    this.save.emit({
      ...value,
      satelliteId: value.satelliteId.trim(),
      timestamp: new Date(value.timestamp).toISOString(), // backend needs a timezone
    });
  }

  reset() {
    this.form.reset();
    this.form.controls.timestamp.setValue(currentTime());
  }
}
