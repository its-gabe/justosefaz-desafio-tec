"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import {
  ApiError,
  DashboardAnalytics,
  getDashboardAnalytics,
} from "@/lib/api";

type ChartStatus = "approved" | "not_approved" | "pending";

const currency = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

const statusOptions: Array<{ key: ChartStatus; label: string; color: string }> = [
  { key: "approved", label: "Aprovadas", color: "#35534b" },
  { key: "not_approved", label: "Não aprovadas", color: "#f36f5d" },
  { key: "pending", label: "Pendentes", color: "#e7b84b" },
];

function formatCurrency(value: string | number): string {
  return currency.format(Number(value));
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "Nao foi possivel carregar os dados analiticos.";
}

function MetricCard({
  label,
  value,
  detail,
  accent,
}: {
  label: string;
  value: string;
  detail: string;
  accent: string;
}) {
  return (
    <article className="rounded-[1.35rem] border border-line bg-white/60 p-5 shadow-card">
      <div className="flex items-center justify-between gap-4">
        <p className="text-xs font-black uppercase tracking-[0.16em] text-ink/45">{label}</p>
        <span className={`h-2.5 w-2.5 rounded-full ${accent}`} />
      </div>
      <p className="mt-5 text-3xl font-black tracking-[-0.05em]">{value}</p>
      <p className="mt-2 text-sm text-ink/55">{detail}</p>
    </article>
  );
}

export default function DashboardPage() {
  const today = new Date();
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [selectedStatus, setSelectedStatus] = useState<ChartStatus>("approved");
  const [analytics, setAnalytics] = useState<DashboardAnalytics | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    setIsLoading(true);
    setError("");
    getDashboardAnalytics(year, month)
      .then((result) => {
        if (mounted) {
          setAnalytics(result);
        }
      })
      .catch((loadError: unknown) => {
        if (mounted) {
          setError(getErrorMessage(loadError));
        }
      })
      .finally(() => {
        if (mounted) {
          setIsLoading(false);
        }
      });
    return () => {
      mounted = false;
    };
  }, [month, year]);

  const pieData = analytics?.status_breakdown ?? [];
  const selectedOption = statusOptions.find((option) => option.key === selectedStatus);
  const selectedLabel = selectedOption?.label ?? "Transações";
  const selectedCount = analytics
    ? {
        approved: analytics.approved_transactions,
        not_approved: analytics.not_approved_transactions,
        pending: analytics.pending_transactions,
      }[selectedStatus]
    : 0;

  const monthOptions = useMemo(
    () =>
      Array.from({ length: 12 }, (_, index) => ({
        value: index + 1,
        label: new Date(2024, index, 1).toLocaleDateString("pt-BR", { month: "long" }),
      })),
    [],
  );

  return (
    <main className="min-h-screen px-5 py-5 text-ink sm:px-8 lg:px-12">
      <div className="mx-auto max-w-7xl">
        <nav className="flex flex-wrap items-center justify-between gap-4 border-b border-line pb-5">
          <a className="flex items-center gap-3" href="/">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-ink text-lg font-black text-mint">
              +
            </span>
            <span className="text-sm font-black uppercase tracking-[0.22em]">PayFlow</span>
          </a>
          <div className="flex items-center gap-2">
            <a
              className="rounded-full bg-ink px-4 py-2 text-xs font-black uppercase tracking-[0.12em] text-paper"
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
            <a
              className="hidden rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.12em] transition-colors hover:bg-ink hover:text-paper sm:inline-flex"
              href="/"
            >
              Comprar
            </a>
          </div>
        </nav>

        <header className="flex flex-col gap-8 py-14 sm:py-20 lg:flex-row lg:items-end lg:justify-between">
          <div className="reveal">
            <p className="text-xs font-black uppercase tracking-[0.24em] text-coral">
              Inteligência da operação
            </p>
            <h1 className="mt-4 max-w-4xl text-5xl font-black leading-[0.92] tracking-[-0.07em] sm:text-7xl">
              O ritmo das suas vendas, sem ruído.
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-ink/60">
              Acompanhe o mês por status, compare dias e encontre rapidamente
              onde a operação está parando.
            </p>
          </div>
          <div className="flex flex-wrap items-end gap-3">
            <label className="text-xs font-black uppercase tracking-[0.12em] text-ink/45">
              Mês
              <select
                className="mt-2 block rounded-xl border border-line bg-white/70 px-4 py-3 text-sm font-bold capitalize outline-none focus:border-ink"
                onChange={(event) => setMonth(Number(event.target.value))}
                value={month}
              >
                {monthOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs font-black uppercase tracking-[0.12em] text-ink/45">
              Ano
              <input
                className="mt-2 block w-24 rounded-xl border border-line bg-white/70 px-4 py-3 text-sm font-bold outline-none focus:border-ink"
                max={2100}
                min={2000}
                onChange={(event) => setYear(Number(event.target.value))}
                type="number"
                value={year}
              />
            </label>
          </div>
        </header>

        {error ? (
          <div className="mb-6 rounded-2xl border border-coral/30 bg-coral/10 p-4 text-sm">
            {error}
          </div>
        ) : null}

        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <MetricCard
            accent="bg-ink"
            detail={`${analytics?.total_transactions ?? 0} transações no período`}
            label="Volume bruto"
            value={analytics ? formatCurrency(analytics.gross_amount) : "-"}
          />
          <MetricCard
            accent="bg-mint"
            detail={`${analytics?.approved_transactions ?? 0} pagamentos aprovados`}
            label="Volume aprovado"
            value={analytics ? formatCurrency(analytics.approved_amount) : "-"}
          />
          <MetricCard
            accent="bg-[#e7b84b]"
            detail={`${analytics?.pending_transactions ?? 0} aguardando decisão`}
            label="Pendentes"
            value={analytics ? String(analytics.pending_transactions) : "-"}
          />
          <MetricCard
            accent="bg-coral"
            detail={`${analytics?.not_approved_transactions ?? 0} fora da aprovação`}
            label="Taxa de sucesso"
            value={analytics ? `${analytics.approval_rate}%` : "-"}
          />
        </section>

        <section className="mt-6 grid gap-6 lg:grid-cols-[0.75fr_1.25fr]">
          <article className="rounded-[1.75rem] border border-line bg-white/60 p-5 shadow-card sm:p-7">
            <div>
              <p className="text-xs font-black uppercase tracking-[0.18em] text-coral">
                Distribuição
              </p>
              <h2 className="mt-3 text-2xl font-black tracking-[-0.05em]">
                Status das transações
              </h2>
              <p className="mt-2 text-sm leading-6 text-ink/55">
                Uma leitura rápida do que foi aprovado, está aguardando ou não passou.
              </p>
            </div>
            <div className="mt-4 h-64">
              {isLoading ? (
                <div className="skeleton h-full rounded-2xl" />
              ) : (
                <ResponsiveContainer height="100%" width="100%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      dataKey="count"
                      innerRadius={62}
                      nameKey="label"
                      outerRadius={96}
                      paddingAngle={4}
                    >
                      {pieData.map((entry) => {
                        const option = statusOptions.find((item) => item.key === entry.status);
                        return <Cell fill={option?.color ?? "#35534b"} key={entry.status} />;
                      })}
                    </Pie>
                    <Tooltip
                      formatter={(value) => [`${value} transações`, "Quantidade"]}
                      contentStyle={{ borderRadius: "14px", border: "1px solid #d8d2c5" }}
                    />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </div>
          </article>

          <article className="rounded-[1.75rem] border border-line bg-white/60 p-5 shadow-card sm:p-7">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <p className="text-xs font-black uppercase tracking-[0.18em] text-coral">
                  Ritmo diário
                </p>
                <h2 className="mt-3 text-2xl font-black tracking-[-0.05em]">
                  {analytics?.month_label ?? "Carregando período"}
                </h2>
                <p className="mt-2 text-sm leading-6 text-ink/55">
                  {selectedLabel}: {selectedCount} transações no mês.
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {statusOptions.map((option) => (
                  <button
                    className={`rounded-full px-3 py-2 text-xs font-black transition-colors ${
                      selectedStatus === option.key
                        ? "bg-ink text-paper"
                        : "border border-line bg-white/50 text-ink/60 hover:bg-mint"
                    }`}
                    key={option.key}
                    onClick={() => setSelectedStatus(option.key)}
                    type="button"
                  >
                    {option.label}
                  </button>
                ))}
              </div>
            </div>
            <div className="mt-6 h-72">
              {isLoading ? (
                <div className="skeleton h-full rounded-2xl" />
              ) : (
                <ResponsiveContainer height="100%" width="100%">
                  <BarChart data={analytics?.daily ?? []} margin={{ bottom: 4, left: -20, right: 8 }}>
                    <CartesianGrid stroke="#d8d2c5" strokeDasharray="3 3" vertical={false} />
                    <XAxis
                      dataKey="label"
                      interval="preserveStartEnd"
                      tick={{ fill: "#6f7975", fontSize: 11 }}
                    />
                    <YAxis allowDecimals={false} tick={{ fill: "#6f7975", fontSize: 11 }} />
                    <Tooltip
                      formatter={(value) => [`${value} transações`, selectedLabel]}
                      labelFormatter={(label) => `Dia ${label}`}
                      contentStyle={{ borderRadius: "14px", border: "1px solid #d8d2c5" }}
                    />
                    <Bar
                      dataKey={selectedStatus}
                      fill={selectedOption?.color ?? "#35534b"}
                      radius={[6, 6, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </article>
        </section>

        <section className="mt-6 rounded-[1.75rem] border border-line bg-ink p-6 text-paper shadow-card sm:p-8">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-xs font-black uppercase tracking-[0.18em] text-mint">
                Leitura executiva
              </p>
              <h2 className="mt-3 text-3xl font-black tracking-[-0.05em]">
                {analytics?.month_label ?? "Seu período"}
              </h2>
            </div>
            <p className="max-w-xl text-sm leading-6 text-paper/60">
              Os números vêm das transações persistidas no PostgreSQL. Como o
              gateway está em staging, as aprovações são simuladas e auditadas localmente.
            </p>
          </div>
          <div className="mt-7 grid gap-3 sm:grid-cols-3">
            {statusOptions.map((option) => {
              const item = pieData.find((entry) => entry.status === option.key);
              return (
                <div className="rounded-2xl border border-paper/15 bg-paper/5 p-4" key={option.key}>
                  <p className="text-xs font-black uppercase tracking-[0.12em] text-paper/50">
                    {option.label}
                  </p>
                  <p className="mt-2 text-2xl font-black">{item?.count ?? 0}</p>
                  <p className="mt-1 text-xs text-paper/50">
                    {formatCurrency(item?.amount ?? "0.00")}
                  </p>
                </div>
              );
            })}
          </div>
        </section>

        <footer className="flex flex-col gap-3 border-t border-line py-6 text-xs font-bold uppercase tracking-[0.12em] text-ink/45 sm:flex-row sm:items-center sm:justify-between">
          <span>PayFlow Analytics / dashboard</span>
          <span>Dados persistidos · PostgreSQL</span>
        </footer>
      </div>
    </main>
  );
}
