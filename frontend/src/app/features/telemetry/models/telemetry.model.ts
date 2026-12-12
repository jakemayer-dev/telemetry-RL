export type HealthStatus = 'healthy' | 'degraded' | 'critical';

export interface Telemetry {
    id: string;
    satelliteId: string;
    timestamp: string;
    altitude: number;
    velocity: number;
    healthStatus: HealthStatus;
}

export type NewTelemetry = Omit<Telemetry, 'id'>;
