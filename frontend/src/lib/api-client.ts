const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"
).replace(/\/$/, "");

type ApiErrorPayload = {
  error?: {
    code?: string;
    message?: string;
  };
};

type RequestOptions = Omit<RequestInit, "body"> & {
  body?: unknown;
  handleUnauthorized?: boolean;
};

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: unknown;

  constructor(
    status: number,
    code: string,
    message: string,
    details: unknown = null,
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

let accessToken: string | null = null;
let unauthorizedHandler: (() => void) | null = null;

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

async function requestWithMetadata<T>(
  path: string,
  { body, headers, handleUnauthorized = true, ...options }: RequestOptions = {},
): Promise<{ data: T; headers: Headers }> {
  const requestHeaders = new Headers(headers);

  if (body !== undefined && !(body instanceof ArrayBuffer)) {
    requestHeaders.set("Content-Type", "application/json");
  }
  if (accessToken) {
    requestHeaders.set("Authorization", `Bearer ${accessToken}`);
  }

  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: requestHeaders,
      body:
        body === undefined
          ? undefined
          : body instanceof ArrayBuffer
            ? body
            : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(
      0,
      "NETWORK_ERROR",
      "Unable to reach Passora. Check your connection and try again.",
    );
  }

  if (response.status === 204) {
    return { data: undefined as T, headers: response.headers };
  }

  const payload = (await response
    .json()
    .catch(() => null)) as ApiErrorPayload | null;

  if (!response.ok) {
    if (response.status === 401 && handleUnauthorized) {
      unauthorizedHandler?.();
    }

    throw new ApiError(
      response.status,
      payload?.error?.code ?? "API_ERROR",
      payload?.error?.message ?? "Passora could not complete that request.",
      payload,
    );
  }

  return { data: payload as T, headers: response.headers };
}

async function request<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  return (await requestWithMetadata<T>(path, options)).data;
}

export const apiClient = {
  get<T>(path: string, options?: RequestOptions): Promise<T> {
    return request<T>(path, { ...options, method: "GET" });
  },
  getWithMetadata<T>(
    path: string,
    options?: RequestOptions,
  ): Promise<{ data: T; headers: Headers }> {
    return requestWithMetadata<T>(path, { ...options, method: "GET" });
  },
  post<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return request<T>(path, { ...options, method: "POST", body });
  },
  patch<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return request<T>(path, { ...options, method: "PATCH", body });
  },
  put<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return request<T>(path, { ...options, method: "PUT", body });
  },
  putBinary<T>(
    path: string,
    body: ArrayBuffer,
    headers: HeadersInit,
  ): Promise<T> {
    return request<T>(path, { method: "PUT", body, headers });
  },
  delete<T>(path: string, options?: RequestOptions): Promise<T> {
    return request<T>(path, { ...options, method: "DELETE" });
  },
};
