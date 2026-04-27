-- ================================================================
--  SUPABASE — Execute este SQL no painel do Supabase
--  Acesse: supabase.com → seu projeto → SQL Editor → New Query
--  Cole tudo abaixo e clique em "Run"
-- ================================================================

-- Tabela 1: Relatórios semanais
create table if not exists relatorios (
  id          bigint generated always as identity primary key,
  data        date not null,
  leads       int,
  conversoes  int,
  cpl         numeric(10,2),
  taxa_conv   numeric(5,2),
  variacao_pct numeric(5,1),
  created_at  timestamptz default now()
);

-- Tabela 2: Monitoramento de anomalias
create table if not exists monitoramento (
  id          bigint generated always as identity primary key,
  hora        timestamptz not null,
  taxa_atual  numeric(5,2),
  media_ref   numeric(5,2),
  variacao    numeric(5,1),
  alertou     boolean default false,
  created_at  timestamptz default now()
);

-- Tabela 3: Scores de leads
create table if not exists leads_scores (
  id                  bigint generated always as identity primary key,
  nome                text,
  email               text,
  cargo               text,
  empresa             text,
  paginas_visitadas   int,
  tempo_site_min      int,
  abriu_email         boolean,
  score               int,
  classificacao       text,
  created_at          timestamptz default now()
);

-- Tabela 4: Log de otimização de budget
create table if not exists budget_log (
  id        bigint generated always as identity primary key,
  data      date not null,
  canais    jsonb,
  pausados  jsonb,
  economia  numeric(10,2),
  created_at timestamptz default now()
);

-- Libera leitura pública (para o dashboard buscar dados)
alter table relatorios    enable row level security;
alter table monitoramento enable row level security;
alter table leads_scores  enable row level security;
alter table budget_log    enable row level security;

create policy "leitura publica" on relatorios    for select using (true);
create policy "leitura publica" on monitoramento for select using (true);
create policy "leitura publica" on leads_scores  for select using (true);
create policy "leitura publica" on budget_log    for select using (true);

create policy "insercao service" on relatorios    for insert with check (true);
create policy "insercao service" on monitoramento for insert with check (true);
create policy "insercao service" on leads_scores  for insert with check (true);
create policy "insercao service" on budget_log    for insert with check (true);
