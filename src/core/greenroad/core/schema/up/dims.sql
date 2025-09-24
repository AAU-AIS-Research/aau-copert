---------------------------------------------
-- Sector dimension
---------------------------------------------
create table if not exists dims.dim_sector (
    sector_no   int              primary key,
    sector_name varchar not null unique
);
insert into dims.dim_sector(sector_no, sector_name) VALUES (0, 'unknown') on conflict do nothing;
create index if not exists dim_sector_sector_name_idx on dims.dim_sector(sector_name);

---------------------------------------------
-- Tier dimension
---------------------------------------------
create table if not exists dims.dim_tier_type(
    type_no   smallint          primary key,
    type_name varchar  not null unique
);
insert into dims.dim_tier_type(type_no, type_name) VALUES (0, 'unknown') on conflict do nothing;
create index if not exists dim_tier_type_type_name_idx on dims.dim_tier_type(type_name);

---------------------------------------------
-- Table dimension
---------------------------------------------
create table if not exists dims.dim_table(
    table_no   int              primary key,
    table_name varchar not null unique
);
insert into dims.dim_table(table_no, table_name) VALUES (0, 'unknown') on conflict do nothing;
create index if not exists dim_table_table_name_idx on dims.dim_table(table_name);

---------------------------------------------
-- Reference dimension
---------------------------------------------
create table if not exists dims.dim_ref(
    ref_no   int              primary key,
    ref_name varchar not null unique
);
insert into dims.dim_ref(ref_no, ref_name) values (0, 'unknown') on conflict do nothing;
create index if not exists dim_ref_ref_name_idx on dims.dim_ref(ref_name);

---------------------------------------------
-- Pollutant source dimension
---------------------------------------------
create table if not exists dims.dim_pollutant_src (
    src_no   smallint         primary key,
    src_name varchar not null unique,
    dsc         varchar
);
insert into dims.dim_pollutant_src(src_no, src_name) values (0, 'unknown') on conflict do nothing;
create index if not exists dim_pollutant_source_source_name_idx on dims.dim_pollutant_src(src_name);

---------------------------------------------
-- Category Size dimension
---------------------------------------------
create table if not exists  dims.dim_cat_size(
    cat_size_no   smallint primary key,
    size_name varchar  not null
);
insert into dims.dim_cat_size(cat_size_no, size_name) values (0, 'unknown') on conflict do nothing;
create index if not exists dim_dim_cat_size_size_name_idx on dims.dim_cat_size(size_name);

---------------------------------------------
-- Engine state dimension
---------------------------------------------
create table if not exists dims.dim_engine_state(
    eng_state_no smallint primary key,
    state_name   varchar  not null
);
insert into dims.dim_engine_state(eng_state_no, state_name) values 
    (0, 'unknown'),
    (1, 'hot'),
    (2, 'cold')
on conflict do nothing;
create index if not exists dim_engine_state_state_name_idx on dims.dim_engine_state(state_name);
