export const API_BASE_URL = "http://localhost:8100";

export const ADMIN_EMAIL = "admin@e2e.passora.test";
export const ADMIN_PASSWORD = "e2e-admin-password-15chars";

export const CUSTOMER_EVENT_CODE = "E2E-CUSTOMER";
export const CUSTOMER_EVENT_NAME = "E2E Customer Journey Event";
export const CONFLICT_EVENT_CODE = "E2E-CONFLICT";
export const CONFLICT_EVENT_NAME = "E2E Inventory Conflict Event";
export const A11Y_EVENT_CODE = "E2E-A11Y";

export const TEST_PASSWORD = "e2e-customer-password-15";

export function uniqueEmail(prefix: string): string {
  return `${prefix}-${Date.now()}-${Math.floor(Math.random() * 1_000_000)}@e2e.passora.test`;
}

export function uniqueEventCode(prefix: string): string {
  return `${prefix}-${Date.now().toString(36).toUpperCase()}`.slice(0, 32);
}
