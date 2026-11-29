const metrics = [
  { label: "Volume aprovado", value: "R$ 18.420", delta: "+12,8%" },
  { label: "Transacoes", value: "246", delta: "+8,4%" },
  { label: "Conversao", value: "86,2%", delta: "+3,1%" },
];

const activity = [
  { name: "Pedido #1048", method: "PIX", value: "R$ 184,00", status: "Aprovado" },
  { name: "Pedido #1047", method: "Checkout", value: "R$ 92,50", status: "Pendente" },
  { name: "Pedido #1046", method: "PIX", value: "R$ 310,00", status: "Aprovado" },
];

export default function Home() {
  return (
    <main className="min-h-screen px-5 py-5 text-ink sm:px-8 lg:px-12">
      <div className="mx-auto max-w-7xl">
        <nav className="flex items-center justify-between border-b border-line pb-5">
          <div className="flex items-center gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-ink text-lg font-black text-mint">
              +
            </span>
            <span className="text-sm font-black uppercase tracking-[0.22em]">
              PayFlow
            </span>
          </div>
          <span className="rounded-full border border-line px-4 py-2 text-xs font-bold uppercase tracking-[0.14em]">
            Sandbox workspace
          </span>
        </nav>

        <section className="grid gap-10 pb-16 pt-14 lg:grid-cols-[1.05fr_0.95fr] lg:items-end lg:pt-24">
          <div>
            <p className="mb-5 text-xs font-black uppercase tracking-[0.24em] text-coral">
              Operacao financeira sem ruido
            </p>
            <h1 className="max-w-3xl text-5xl font-black leading-[0.95] tracking-[-0.06em] sm:text-7xl">
              Clareza para cada pagamento.
            </h1>
            <p className="mt-7 max-w-xl text-lg leading-8 text-ink/65">
              Um painel enxuto para pequenos negocios acompanharem pedidos,
              pagamentos e sinais importantes da operacao em um so lugar.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <button className="rounded-full bg-ink px-6 py-3 text-sm font-bold text-paper transition-transform hover:-translate-y-1">
                Ver pedidos
              </button>
              <button className="rounded-full border border-ink/20 bg-white/40 px-6 py-3 text-sm font-bold transition-colors hover:bg-mint">
                Explorar dashboard
              </button>
            </div>
          </div>

          <div className="paper-grid relative overflow-hidden rounded-[2rem] border border-line bg-white/45 p-5 shadow-card sm:p-7">
            <div className="absolute -right-12 -top-16 h-40 w-40 rounded-full bg-mint/70 blur-2xl" />
            <div className="relative">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-bold uppercase tracking-[0.18em] text-ink/45">
                    Resumo de hoje
                  </p>
                  <p className="mt-2 text-3xl font-black tracking-[-0.04em]">
                    R$ 2.840,50
                  </p>
                </div>
                <span className="rounded-full bg-mint px-3 py-1 text-xs font-black">
                  +18,4%
                </span>
              </div>
              <div className="mt-12 flex h-32 items-end gap-2">
                {[32, 48, 42, 70, 58, 83, 96, 74, 110, 92, 124, 116].map(
                  (height, index) => (
                    <div
                      className="flex-1 rounded-t-md bg-ink/85 transition-colors hover:bg-coral"
                      key={index}
                      style={{ height: `${height}px` }}
                    />
                  ),
                )}
              </div>
              <div className="mt-4 flex justify-between text-[11px] font-bold uppercase tracking-[0.14em] text-ink/40">
                <span>01 Mai</span>
                <span>12 Mai</span>
              </div>
            </div>
          </div>
        </section>

        <section className="grid gap-4 border-y border-line py-5 md:grid-cols-3">
          {metrics.map((metric) => (
            <div className="rounded-2xl bg-white/35 p-5" key={metric.label}>
              <div className="flex items-center justify-between">
                <p className="text-xs font-bold uppercase tracking-[0.14em] text-ink/50">
                  {metric.label}
                </p>
                <span className="text-xs font-black text-coral">{metric.delta}</span>
              </div>
              <p className="mt-4 text-3xl font-black tracking-[-0.05em]">{metric.value}</p>
            </div>
          ))}
        </section>

        <section className="grid gap-8 py-14 lg:grid-cols-[0.8fr_1.2fr]">
          <div>
            <p className="text-xs font-black uppercase tracking-[0.2em] text-coral">
              Atividade recente
            </p>
            <h2 className="mt-4 text-3xl font-black tracking-[-0.05em]">
              O que esta acontecendo agora.
            </h2>
            <p className="mt-4 max-w-sm leading-7 text-ink/60">
              A fundacao do produto esta pronta para receber o fluxo real de
              catalogo, pedido e pagamento no sandbox.
            </p>
          </div>
          <div className="rounded-[1.5rem] border border-line bg-white/50 p-3">
            {activity.map((item) => (
              <div
                className="grid gap-3 border-b border-line px-4 py-4 last:border-b-0 sm:grid-cols-[1fr_auto_auto] sm:items-center"
                key={item.name}
              >
                <div>
                  <p className="font-bold">{item.name}</p>
                  <p className="mt-1 text-xs font-bold uppercase tracking-[0.14em] text-ink/45">
                    {item.method}
                  </p>
                </div>
                <p className="text-sm font-black">{item.value}</p>
                <span
                  className={`w-fit rounded-full px-3 py-1 text-xs font-black ${
                    item.status === "Aprovado"
                      ? "bg-mint"
                      : "bg-amber-100 text-amber-900"
                  }`}
                >
                  {item.status}
                </span>
              </div>
            ))}
          </div>
        </section>

        <footer className="flex flex-col gap-3 border-t border-line py-6 text-xs font-bold uppercase tracking-[0.12em] text-ink/45 sm:flex-row sm:items-center sm:justify-between">
          <span>PayFlow Analytics / fase 1</span>
          <span>FastAPI + Next.js + PostgreSQL</span>
        </footer>
      </div>
    </main>
  );
}
