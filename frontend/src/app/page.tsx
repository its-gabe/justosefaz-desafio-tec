"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

import {
  ApiError,
  createOrder,
  createPayment,
  CustomerDetails,
  getProducts,
  Payment,
  Product,
  syncPayment,
} from "@/lib/api";

type CartItem = Product & {
  quantity: number;
};

const currency = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

const statusLabels: Record<string, string> = {
  pending: "Pendente",
  approved: "Aprovado",
  rejected: "Recusado",
  cancelled: "Cancelado",
  expired: "Expirado",
  failed: "Falhou",
};

function formatCurrency(value: string | number): string {
  return currency.format(Number(value));
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "Nao foi possivel concluir a solicitacao. Tente novamente.";
}

function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`status-badge status-${status}`}>
      {statusLabels[status] ?? status}
    </span>
  );
}

export default function Home() {
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<CartItem[]>([]);
  const [customer, setCustomer] = useState<CustomerDetails>({
    name: "",
    email: "",
    phone: "",
  });
  const [method, setMethod] = useState("PIX");
  const [payment, setPayment] = useState<Payment | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSyncing, setIsSyncing] = useState(false);
  const [apiError, setApiError] = useState("");
  const [checkoutError, setCheckoutError] = useState("");

  useEffect(() => {
    getProducts()
      .then(setProducts)
      .catch((error: unknown) => setApiError(getErrorMessage(error)))
      .finally(() => setIsLoading(false));
  }, []);

  const cartTotal = useMemo(
    () => cart.reduce((total, item) => total + Number(item.price) * item.quantity, 0),
    [cart],
  );

  function addToCart(product: Product) {
    setPayment(null);
    setCart((currentCart) => {
      const existing = currentCart.find((item) => item.id === product.id);
      if (existing) {
        return currentCart.map((item) =>
          item.id === product.id
            ? { ...item, quantity: Math.min(item.quantity + 1, 100) }
            : item,
        );
      }
      return [...currentCart, { ...product, quantity: 1 }];
    });
  }

  function changeQuantity(productId: string, quantity: number) {
    if (quantity <= 0) {
      setCart((currentCart) => currentCart.filter((item) => item.id !== productId));
      return;
    }
    setCart((currentCart) =>
      currentCart.map((item) =>
        item.id === productId
          ? { ...item, quantity: Math.min(quantity, 100) }
          : item,
      ),
    );
  }

  async function submitCheckout(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!cart.length) {
      setCheckoutError("Adicione pelo menos um produto ao pedido.");
      return;
    }

    setIsSubmitting(true);
    setCheckoutError("");
    try {
      const order = await createOrder(
        cart.map((item) => ({
          product_id: item.id,
          quantity: item.quantity,
        })),
      );
      const idempotencyKey =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID()
          : `payflow-${Date.now()}-${Math.random().toString(16).slice(2)}`;
      const createdPayment = await createPayment(
        { order_id: order.id, method: method || undefined, customer },
        idempotencyKey,
      );
      setPayment(createdPayment);
      setCart([]);
    } catch (error) {
      setCheckoutError(getErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function refreshPaymentStatus() {
    if (!payment) {
      return;
    }
    setIsSyncing(true);
    setCheckoutError("");
    try {
      setPayment(await syncPayment(payment.id));
    } catch (error) {
      setCheckoutError(getErrorMessage(error));
    } finally {
      setIsSyncing(false);
    }
  }

  return (
    <main className="min-h-screen px-5 py-5 text-ink sm:px-8 lg:px-12">
      <div className="mx-auto max-w-7xl">
        <nav className="flex flex-wrap items-center justify-between gap-4 border-b border-line pb-5">
          <div className="flex items-center gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-ink text-lg font-black text-mint">
              +
            </span>
            <span className="text-sm font-black uppercase tracking-[0.22em]">PayFlow</span>
          </div>
          <div className="flex items-center gap-2">
            <a
              className="rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.12em] transition-colors hover:bg-ink hover:text-paper"
              href="/dashboard"
            >
              Dashboard
            </a>
            <a
              className="rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.12em] transition-colors hover:bg-ink hover:text-paper"
              href="/approvals"
            >
              Aprovações
            </a>
            <span className="hidden rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.12em] sm:inline-flex">
              Compra sandbox
            </span>
          </div>
        </nav>

        <section className="grid gap-10 pb-16 pt-14 lg:grid-cols-[1fr_0.8fr] lg:items-end lg:pt-24">
          <div className="reveal">
            <p className="mb-5 text-xs font-black uppercase tracking-[0.24em] text-coral">
              Loja PayFlow
            </p>
            <h1 className="max-w-3xl text-5xl font-black leading-[0.95] tracking-[-0.06em] sm:text-7xl">
              Monte seu pedido. O resto fica rastreado.
            </h1>
            <p className="mt-7 max-w-xl text-lg leading-8 text-ink/65">
              Escolha um produto, crie a cobrança em staging e acompanhe o
              resultado na área de operação.
            </p>
          </div>
          <div className="paper-grid rounded-[2rem] border border-line bg-white/45 p-6 shadow-card sm:p-8">
            <p className="text-xs font-black uppercase tracking-[0.18em] text-ink/45">
              Fluxo vertical
            </p>
            <div className="mt-6 grid grid-cols-3 gap-3 text-center text-xs font-black uppercase tracking-[0.1em]">
              <div className="rounded-2xl bg-white/70 p-4">Produto</div>
              <div className="rounded-2xl bg-mint p-4">Pedido</div>
              <div className="rounded-2xl bg-ink p-4 text-paper">Pagamento</div>
            </div>
            <p className="mt-5 text-sm leading-6 text-ink/55">
              O total é recalculado pelo backend e cada tentativa fica disponível
              para aprovação e auditoria.
            </p>
          </div>
        </section>

        {apiError ? (
          <div className="mb-8 rounded-2xl border border-coral/30 bg-coral/10 p-5 text-sm">
            {apiError}
          </div>
        ) : null}

        <section className="grid gap-8 pb-14 lg:grid-cols-[1.1fr_0.9fr]">
          <div>
            <div className="flex items-end justify-between gap-5">
              <div>
                <p className="text-xs font-black uppercase tracking-[0.2em] text-coral">
                  Catálogo
                </p>
                <h2 className="mt-4 text-3xl font-black tracking-[-0.05em]">
                  Escolha o que vai para o checkout.
                </h2>
              </div>
              <span className="hidden rounded-full border border-line px-3 py-2 text-xs font-bold uppercase tracking-[0.12em] sm:block">
                {cart.length} {cart.length === 1 ? "item" : "itens"}
              </span>
            </div>
            <p className="mt-4 max-w-xl leading-7 text-ink/60">
              Os preços abaixo são apenas uma leitura para o cliente. O total final
              é calculado com os valores persistidos no banco.
            </p>

            <div className="mt-8 grid gap-4 sm:grid-cols-2">
              {isLoading
                ? [1, 2, 3].map((item) => (
                    <div className="skeleton h-52 rounded-[1.5rem] border border-line" key={item} />
                  ))
                : products.map((product) => (
                    <article
                      className="group rounded-[1.5rem] border border-line bg-white/55 p-5 transition-transform hover:-translate-y-1 hover:shadow-card"
                      key={product.id}
                    >
                      <div className="flex items-start justify-between gap-4">
                        <span className="grid h-11 w-11 place-items-center rounded-2xl bg-mint text-xl font-black">
                          +
                        </span>
                        <span className="text-lg font-black">{formatCurrency(product.price)}</span>
                      </div>
                      <h3 className="mt-8 text-xl font-black tracking-[-0.03em]">{product.name}</h3>
                      <p className="mt-2 min-h-12 text-sm leading-6 text-ink/60">
                        {product.description}
                      </p>
                      <button
                        className="mt-5 w-full rounded-xl bg-ink px-4 py-3 text-sm font-black text-paper transition-colors hover:bg-coral"
                        onClick={() => addToCart(product)}
                        type="button"
                      >
                        Adicionar ao pedido
                      </button>
                    </article>
                  ))}
            </div>
            {!isLoading && !products.length ? (
              <div className="mt-8 rounded-2xl border border-dashed border-line p-8 text-center text-sm text-ink/60">
                Nenhum produto ativo foi encontrado. Rode a migration inicial da API.
              </div>
            ) : null}
          </div>

          <aside className="h-fit rounded-[1.75rem] border border-ink bg-ink p-5 text-paper shadow-card sm:p-7">
            <div className="flex items-start justify-between gap-5">
              <div>
                <p className="text-xs font-black uppercase tracking-[0.18em] text-mint">Checkout</p>
                <h2 className="mt-3 text-2xl font-black tracking-[-0.04em]">Feche este pedido.</h2>
              </div>
              <span className="rounded-full border border-paper/20 px-3 py-1 text-xs font-black">
                Juntos Se Faz
              </span>
            </div>

            {cart.length ? (
              <div className="mt-8 space-y-3">
                {cart.map((item) => (
                  <div className="flex items-center justify-between gap-3 border-b border-paper/15 pb-3" key={item.id}>
                    <div className="min-w-0">
                      <p className="truncate font-bold">{item.name}</p>
                      <p className="mt-1 text-xs text-paper/55">{formatCurrency(item.price)} cada</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <button
                        aria-label={`Diminuir quantidade de ${item.name}`}
                        className="grid h-7 w-7 place-items-center rounded-full border border-paper/25 text-sm hover:bg-paper/10"
                        onClick={() => changeQuantity(item.id, item.quantity - 1)}
                        type="button"
                      >
                        -
                      </button>
                      <span className="w-5 text-center text-sm font-black">{item.quantity}</span>
                      <button
                        aria-label={`Aumentar quantidade de ${item.name}`}
                        className="grid h-7 w-7 place-items-center rounded-full border border-paper/25 text-sm hover:bg-paper/10"
                        onClick={() => changeQuantity(item.id, item.quantity + 1)}
                        type="button"
                      >
                        +
                      </button>
                    </div>
                  </div>
                ))}
                <div className="flex items-end justify-between pt-3">
                  <span className="text-xs font-bold uppercase tracking-[0.14em] text-paper/55">
                    Total estimado
                  </span>
                  <span className="text-2xl font-black">{formatCurrency(cartTotal)}</span>
                </div>
              </div>
            ) : (
              <div className="mt-8 rounded-2xl border border-dashed border-paper/20 p-6 text-center text-sm text-paper/60">
                Seu pedido aparece aqui quando você escolher um produto.
              </div>
            )}

            <form className="mt-8 space-y-4" onSubmit={submitCheckout}>
              <div>
                <label className="field-label" htmlFor="customer-name">Nome</label>
                <input
                  className="field-input"
                  id="customer-name"
                  onChange={(event) => setCustomer((current) => ({ ...current, name: event.target.value }))}
                  placeholder="Como devemos te chamar?"
                  required
                  value={customer.name}
                />
              </div>
              <div>
                <label className="field-label" htmlFor="customer-email">E-mail</label>
                <input
                  className="field-input"
                  id="customer-email"
                  onChange={(event) => setCustomer((current) => ({ ...current, email: event.target.value }))}
                  placeholder="voce@empresa.com"
                  required
                  type="email"
                  value={customer.email}
                />
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="field-label" htmlFor="customer-phone">Telefone</label>
                  <input
                    className="field-input"
                    id="customer-phone"
                    onChange={(event) => setCustomer((current) => ({ ...current, phone: event.target.value }))}
                    placeholder="Opcional"
                    value={customer.phone}
                  />
                </div>
                <div>
                  <label className="field-label" htmlFor="payment-method">Método</label>
                  <select
                    className="field-input"
                    id="payment-method"
                    onChange={(event) => setMethod(event.target.value)}
                    value={method}
                  >
                    <option value="PIX">PIX</option>
                    <option value="">Escolher no checkout</option>
                  </select>
                </div>
              </div>

              {checkoutError ? (
                <p aria-live="polite" className="rounded-xl bg-coral/15 p-3 text-sm text-paper">
                  {checkoutError}
                </p>
              ) : null}

              <button
                className="w-full rounded-xl bg-mint px-4 py-3 text-sm font-black text-ink transition-transform hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-50"
                disabled={isSubmitting || !cart.length}
                type="submit"
              >
                {isSubmitting ? "Criando pagamento..." : "Criar pagamento sandbox"}
              </button>
            </form>
          </aside>
        </section>

        {payment ? (
          <section className="payment-result reveal rounded-[1.75rem] border border-line bg-white/60 p-6 shadow-card sm:p-8">
            <div className="flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <p className="text-xs font-black uppercase tracking-[0.2em] text-coral">Pagamento criado</p>
                <h2 className="mt-3 text-3xl font-black tracking-[-0.05em]">
                  Pagamento {statusLabels[payment.status]?.toLowerCase() ?? payment.status}.
                </h2>
                <p className="mt-3 max-w-2xl leading-7 text-ink/60">
                  Revise pagamentos pendentes na tela de aprovações. O dashboard
                  separa os resultados por mês e por dia.
                </p>
              </div>
              <StatusBadge status={payment.status} />
            </div>
            <div className="mt-8 grid gap-4 sm:grid-cols-3">
              <div className="rounded-2xl bg-paper/80 p-4">
                <p className="text-xs font-bold uppercase tracking-[0.12em] text-ink/45">Valor</p>
                <p className="mt-2 text-xl font-black">{formatCurrency(payment.amount)}</p>
              </div>
              <div className="rounded-2xl bg-paper/80 p-4">
                <p className="text-xs font-bold uppercase tracking-[0.12em] text-ink/45">Método</p>
                <p className="mt-2 text-xl font-black">{payment.method}</p>
              </div>
              <div className="rounded-2xl bg-paper/80 p-4">
                <p className="text-xs font-bold uppercase tracking-[0.12em] text-ink/45">Referência</p>
                <p className="mt-2 truncate text-sm font-black">{payment.gateway_payment_id ?? payment.id}</p>
              </div>
            </div>
            <div className="mt-6 flex flex-wrap gap-3">
              <a
                className="rounded-full bg-ink px-5 py-3 text-sm font-black text-paper transition-transform hover:-translate-y-0.5"
                href="/approvals"
              >
                Ir para aprovações
              </a>
              {payment.status === "pending" ? (
                <button
                  className="rounded-full border border-ink/20 px-5 py-3 text-sm font-black transition-colors hover:bg-mint disabled:opacity-50"
                  disabled={isSyncing}
                  onClick={refreshPaymentStatus}
                  type="button"
                >
                  {isSyncing ? "Consultando..." : "Atualizar status"}
                </button>
              ) : null}
            </div>
          </section>
        ) : null}

        <footer className="flex flex-col gap-3 border-t border-line py-6 text-xs font-bold uppercase tracking-[0.12em] text-ink/45 sm:flex-row sm:items-center sm:justify-between">
          <span>PayFlow Analytics / product checkout</span>
          <span>FastAPI + Next.js + PostgreSQL</span>
        </footer>
      </div>
    </main>
  );
}
