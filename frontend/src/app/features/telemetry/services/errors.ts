import { HttpErrorResponse } from '@angular/common/http';

export function getErrorMessage(err: HttpErrorResponse): string {
  if (err.status === 0) {
    return 'Could not connect to the server';
  }
  if (typeof err.error?.detail === 'string') {
    return err.error.detail;
  }
  return 'Request failed with status ' + err.status;
}
