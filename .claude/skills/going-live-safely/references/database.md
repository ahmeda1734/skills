# Changing tables that hold people's data

From ECC `database-migrations` (229a81a, MIT, `../LICENSE-ECC.txt`), shortened. Every claim marked «tried» was run here
on PostgreSQL 16 on 2027-01-01.

## Rules

Every change is a migration file; one that has run is never edited. In production, going back is a new migration forward.
Schema and data go in separate ones. Try it on a copy with real sizes. Know how to restore before anything is dropped,
and ask the person before running anything on the live database.

## Locks

Most forms of `ALTER TABLE` need the table alone. While it **waits** for one long query, every new reader queues behind it (tried): the
site stops. Start with `set lock_timeout = '2s';`, and run again if it gives up.

## Columns and constraints

- A nullable column, or one with a fixed default: no rewrite. A changing default (`clock_timestamp()`) rewrites the whole
  table. `not null` without a default fails on a filled table. (All tried.)
- Making a filled column `not null` without a long scan under lock (tried):

```sql
alter table t add constraint c_set check (c is not null) not valid;  -- instant
alter table t validate constraint c_set;                             -- scans, writes go on
alter table t alter column c set not null;                           -- no second scan
```

Foreign keys the same way: `not valid` first, `validate` after.

## Indexes

`create index concurrently` lets writes go on. It cannot run in a transaction, and a migration file sent as one string
is one: **alone in its file** (tried). A build that fails leaves a dead index behind, and `if not exists` then answers
«already exists, skipping», so the retry looks done and there is no index (tried). Look, drop, build again:

```sql
select indexrelid::regclass from pg_index where not indisvalid;
drop index concurrently u_email;
```

## Filling a new column

By ranges of the key, only rows that differ, one commit per range (tried, with an empty source value and a locked row):

```sql
do $$ declare lo bigint; hi bigint; begin
  select min(id), max(id) into lo, hi from users;
  while lo <= hi loop
    update users set norm = lower(email)
     where id >= lo and id < lo + 10000 and norm is distinct from lower(email);
    commit;
    lo := lo + 10000;
  end loop;
end $$;
select count(*) from users where norm is distinct from lower(email);   -- must be 0
```

**Not** «while some are null, take the next 10000»: with an empty source it never ends, and with `skip locked` it ends
while rows are still empty (both tried; the first is the example ECC ships).

## Renaming or removing a column while the site runs

1. Add the new column. 2. Release code that reads the old one and writes **both**, on every path (jobs, imports, admin
tools too); wait until the old code is gone. 3. Fill as above; zero differences. 4. Release code that reads the new one,
still writing both: this is the way back. 5. After that time, stop writing the old, move constraints and indexes, check
nothing else reads it. 6. Drop it in a later migration.

Removing only: first a release that no longer mentions it, then the drop.

Where the tool cannot say something (`concurrently`, a backfill), make an empty migration and write the SQL by hand
(Prisma: `migrate dev --create-only`).
