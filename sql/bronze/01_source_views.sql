-- Bronze layer: raw, unconformed views over the landed CSV extracts.
-- In Microsoft Fabric this maps to Lakehouse bronze tables populated by a
-- Data Factory copy activity; locally these are DuckDB views over
-- data/raw and data/reference so the same SQL can be pointed at either.
create or replace view bronze.ai_use_cases as
    select * from read_csv_auto('data/raw/ai_use_cases.csv', header=true);

create or replace view bronze.ai_systems as
    select * from read_csv_auto('data/raw/ai_systems.csv', header=true);

create or replace view bronze.model_versions as
    select * from read_csv_auto('data/raw/model_versions.csv', header=true);

create or replace view bronze.business_units as
    select * from read_csv_auto('data/raw/business_units.csv', header=true);

create or replace view bronze.owners as
    select * from read_csv_auto('data/raw/owners.csv', header=true);

create or replace view bronze.vendors as
    select * from read_csv_auto('data/raw/vendors.csv', header=true);

create or replace view bronze.datasets as
    select * from read_csv_auto('data/raw/datasets.csv', header=true);

create or replace view bronze.use_case_datasets as
    select * from read_csv_auto('data/raw/use_case_datasets.csv', header=true);

create or replace view bronze.control_assessments as
    select * from read_csv_auto('data/raw/control_assessments.csv', header=true);

create or replace view bronze.approvals as
    select * from read_csv_auto('data/raw/approvals.csv', header=true);

create or replace view bronze.review_schedule as
    select * from read_csv_auto('data/raw/review_schedule.csv', header=true);

create or replace view bronze.incidents as
    select * from read_csv_auto('data/raw/incidents.csv', header=true);

create or replace view bronze.monitoring_results as
    select * from read_csv_auto('data/raw/monitoring_results.csv', header=true);

create or replace view bronze.vendor_risk_assessments as
    select * from read_csv_auto('data/raw/vendor_risk_assessments.csv', header=true);

create or replace view bronze.control_library as
    select * from read_csv_auto('data/reference/control_library.csv', header=true);
