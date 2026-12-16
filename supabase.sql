create table eleccion (id int primary key, ronda bigint, pregunta text, opcion0 text, opcion1 text, fase text, resultado jsonb);
create table admins (nombre text primary key, h jsonb not null, parcial jsonb);
create table votos (nombre text primary key, alfa text unique not null, voto jsonb not null);
grant select, insert, update, delete on eleccion, admins, votos to anon;
-- Solo pasa quien envíe APP_SECRET (aquí va únicamente su hash SHA-256). Ya aplicado en votacion-helios.
alter table eleccion enable row level security;
create policy solo_servidor on eleccion for all to anon
  using (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc')
  with check (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc');
alter table admins enable row level security;
create policy solo_servidor on admins for all to anon
  using (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc')
  with check (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc');
alter table votos enable row level security;
create policy solo_servidor on votos for all to anon
  using (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc')
  with check (encode(sha256(convert_to(coalesce(current_setting('request.headers', true)::json->>'x-helios-secret',''),'UTF8')),'hex') = 'e992e76d9c807179dc197dc1352d81e08ad778603f8336639fc093503007a2bc');
