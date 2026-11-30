export type Product = {
  id: string;
  name: string;
  description: string | null;
  price: string;
  active: boolean;
};

export type Order = {
  id: string;
  status: string;
  total_amount: string;
  items: Array<{
    id: string;
    product_id: string;
    product_name: string;
    quantity: number;
    unit_price: string;
    subtotal: string;
  }>;
};

export type Payment = {
  id: string;
  order_id: string;
  gateway: string;
  gateway_payment_id: string | null;
  amount: string;
  method: string;
  status: string;
  external_status: string | null;
  checkout_url: string | null;
};

export type DashboardSummary = {
  total_transactions: number;
  approved_transactions: number;
  pending_transactions: number;
  approved_amount: string;
  approval_rate: string;
  recent_payments: Array<{
    id: string;
    order_id: string;
    amount: string;
    method: string;
    status: string;
  }>;
};

export type DashboardAnalytics = {
  year: number;
  month: number;
  month_label: string;
  total_transactions: number;
  approved_transactions: number;
  pending_transactions: number;
  not_approved_transactions: number;
  gross_amount: string;
  approved_amount: string;
  approval_rate: string;
  status_breakdown: Array<{
    status: string;
    label: string;
    count: number;
    amount: string;
  }>;
  daily: Array<{
    date: string;
    label: string;
    total: number;
    approved: number;
    pending: number;
    not_approved: number;
  }>;
};
export type CustomerDetails = {
  name?: string;
  email?: string;
  phone?: string;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

const apiUrl = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${apiUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });
  } catch {
    throw new ApiError("Nao foi possivel conectar a API.", 0);
  }

  if (!response.ok) {
    let message = "A API recusou a solicitacao.";
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) {
        message = body.detail;
      }
    } catch {
      // Keep the generic message when the API does not return JSON.
    }
    throw new ApiError(message, response.status);
  }

  return (await response.json()) as T;
}

export function getProducts(): Promise<Product[]> {
  return request<Product[]>("/api/v1/products");
}

export function getDashboardSummary(): Promise<DashboardSummary> {
  return request<DashboardSummary>("/api/v1/dashboard/summary");
}

export function getDashboardAnalytics(year: number, month: number): Promise<DashboardAnalytics> {
  return request<DashboardAnalytics>(`/api/v1/dashboard/analytics?year=${year}&month=${month}`);
}

export function getPayments(): Promise<Payment[]> {
  return request<Payment[]>("/api/v1/payments");
}

export function createOrder(items: Array<{ product_id: string; quantity: number }>): Promise<Order> {
  return request<Order>("/api/v1/orders", {
    method: "POST",
    body: JSON.stringify({ items }),
  });
}

export function createPayment(
  payload: {
    order_id: string;
    method?: string;
    customer: CustomerDetails;
  },
  idempotencyKey: string,
): Promise<Payment> {
  return request<Payment>("/api/v1/payments", {
    method: "POST",
    headers: {
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify(payload),
  });
}

export function syncPayment(paymentId: string): Promise<Payment> {
  return request<Payment>(`/api/v1/payments/${paymentId}/sync`, {
    method: "POST",
  });
}

export function approvePayment(paymentId: string): Promise<Payment> {
  return request<Payment>(`/api/v1/payments/${paymentId}/approve`, {
    method: "POST",
  });
}
