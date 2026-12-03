-- L3T2: baza de date topspin, schema django si userul aplicatiei.
-- Se ruleaza o singura data, din PowerShell, in folderul proiectului:
--   & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -f creare_user.sql

-- Baza de date si schema in care Django creeaza tabelele (search_path=django, Curs 3, slide 3).
CREATE DATABASE topspin;
\c topspin
CREATE SCHEMA django;

-- Userul aplicatiei si drepturile lui (Curs 3, slide 5).
CREATE USER topspin WITH ENCRYPTED PASSWORD 'topspin';
GRANT ALL ON DATABASE topspin TO topspin ;
ALTER ROLE topspin SET search_path = django, public;
GRANT ALL ON SCHEMA django to topspin ;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA django TO topspin ;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA django TO topspin ;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA django TO topspin ;
