"use client";

import { useEffect, useMemo, useState } from "react";

import {
  ApiError,
  approvePayment,
  getPayments,
  Payment,
} from "@/lib/api";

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

function formatCurrency(value: string): string {
  return currency.format(Number(value));
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "Nao foi possivel concluir a solicitacao.";
}

function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`status-badge status-${status}`}>
      {statusLabels[status] ?? status}
    </span>
  );
}

export default function ApprovalsPage() {
  const [payments, setPayments] = useState<Payment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [approvingId, setApprovingId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadPayments() {
    setIsLoading(true);
    setError("");
    try {
      setPayments(await getPayments());
    } catch (loadError) {
      setError(getErrorMessage(loadError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadPayments();
  }, []);

  const pendingPayments = useMemo(
    () => payments.filter((payment) => payment.status === "pending"),
    [payments],
  );

  async function handleApprove(payment: Payment) {
    setApprovingId(payment.id);
    setError("");
    setNotice("");
    try {
      const updatedPayment = await approvePayment(payment.id);
      setPayments((current) =>
        current.map((item) => (item.id === updatedPayment.id ? updatedPayment : item)),
      );
      setNotice("Pagamento aprovado.");
    } catch (approvalError) {
      setError(getErrorMessage(approvalError));
    } finally {
      setApprovingId(null);
    }
  }

  return (
    <main className="min-h-screen px-5 py-5 text-ink sm:px-8 lg:px-12">
      <div className="mx-auto max-w-6xl">
        <nav className="flex items-center justify-between border-b border-line pb-5">
          <a className="flex items-center gap-3" href="/">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-ink text-lg font-black text-mint">
              +
            </span>
            <span className="text-sm font-black uppercase tracking-[0.22em]">PayFlow</span>
          </a>
          <a
            className="rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.14em] transition-colors hover:bg-ink hover:text-paper"
            href="/"
          >
            Voltar ao dashboard
          </a>
        </nav>

        <header className="reveal py-14 sm:py-20">
          <p className="text-xs font-black uppercase tracking-[0.24em] text-coral">
            Operacao controlada
          </p>
          <div className="mt-4 flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
            <div>
              <h1 className="max-w-3xl text-5xl font-black leading-[0.95] tracking-[-0.06em] sm:text-7xl">
                Aprove pagamentos com rastreabilidade.
              </h1>
              <p className="mt-6 max-w-2xl text-lg leading-8 text-ink/65">
                Esta tela simula a confirmação do staging, chama o gateway e
                registra a transição local antes de alimentar o dashboard.
              </p>
            </div>
            <div className="rounded-[1.5rem] border border-line bg-white/55 p-5 shadow-card">
              <p className="text-xs font-black uppercase tracking-[0.14em] text-ink/45">
                Aguardando revisão
              </p>
              <p className="mt-2 text-4xl font-black">{pendingPayments.length}</p>
              <p className="mt-1 text-sm text-ink/55">pagamentos pendentes</p>
            </div>
          </div>
        </header>

        {error ? (
          <div className="mb-6 rounded-2xl border border-coral/30 bg-coral/10 p-4 text-sm">
            {error}
          </div>
        ) : null}
        {notice ? (
          <div className="mb-6 rounded-2xl border border-mint bg-mint/50 p-4 text-sm font-bold">
            {notice}
          </div>
        ) : null}

        <section className="overflow-hidden rounded-[1.75rem] border border-line bg-white/60 shadow-card">
          <div className="flex flex-col gap-3 border-b border-line p-5 sm:flex-row sm:items-center sm:justify-between sm:p-7">
            <div>
              <p className="text-xs font-black uppercase tracking-[0.18em] text-coral">
                Fila de pagamentos
              </p>
              <h2 className="mt-2 text-2xl font-black tracking-[-0.04em]">
                Revisão manual do sandbox
              </h2>
            </div>
            <button
              className="rounded-full border border-ink/20 px-4 py-2 text-xs font-black uppercase tracking-[0.12em] transition-colors hover:bg-mint disabled:opacity-50"
              disabled={isLoading}
              onClick={() => void loadPayments()}
              type="button"
            >
              Atualizar lista
            </button>
          </div>

          {isLoading ? (
            <div className="grid gap-4 p-5 sm:p-7">
              {[1, 2, 3].map((item) => (
                <div className="skeleton h-24 rounded-2xl" key={item} />
              ))}
            </div>
          ) : payments.length ? (
            <div className="divide-y divide-line">
              {payments.map((payment) => (
                <article
                  className="grid gap-5 p-5 sm:grid-cols-[1fr_auto_auto] sm:items-center sm:p-7"
                  key={payment.id}
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-3">
                      <p className="font-black">
                        Pedido {payment.order_id.slice(0, 8)}
                      </p>
                      <StatusBadge status={payment.status} />
                    </div>
                    <p className="mt-2 truncate text-xs font-bold uppercase tracking-[0.12em] text-ink/45">
                      {payment.gateway_payment_id ?? payment.id}
                    </p>
                  </div>
                  <div>
                    <p className="text-lg font-black">{formatCurrency(payment.amount)}</p>
                    <p className="mt-1 text-xs font-bold uppercase tracking-[0.12em] text-ink/45">
                      {payment.method} · {payment.gateway}
                    </p>
                  </div>
                  {payment.status === "pending" ? (
                    <button
                      className="rounded-full bg-ink px-5 py-3 text-sm font-black text-paper transition-transform hover:-translate-y-0.5 disabled:cursor-wait disabled:opacity-50"
                      disabled={approvingId === payment.id}
                      onClick={() => void handleApprove(payment)}
                      type="button"
                    >
                      {approvingId === payment.id ? "Confirmando..." : "Aprovar pagamento"}
                    </button>
                  ) : (
                    <span className="text-right text-xs font-bold uppercase tracking-[0.12em] text-ink/40">
                      Sem ações
                    </span>
                  )}
                </article>
              ))}
            </div>
          ) : (
            <div className="p-12 text-center text-sm text-ink/55">
              Nenhum pagamento foi criado ainda. Volte ao dashboard para iniciar um pedido.
            </div>
          )}
        </section>

        <footer className="flex flex-col gap-3 border-t border-line py-6 text-xs font-bold uppercase tracking-[0.12em] text-ink/45 sm:flex-row sm:items-center sm:justify-between">
          <span>PayFlow Analytics / approval workflow</span>
          <span>Gateway staging · PostgreSQL</span>
        </footer>
      </div>
    </main>
  );
}
