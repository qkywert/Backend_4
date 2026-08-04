CREATE USER readonly_user WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE shopapi TO readonly_user;
\c shopapi
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT SELECT ON TABLES TO readonly_user;
CREATE TABLE IF NOT EXISTS address (
    id UUID PRIMARY KEY,
    country VARCHAR NOT NULL,
    city VARCHAR NOT NULL,
    street VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS image (
    id UUID PRIMARY KEY,
    image BYTEA NOT NULL
);
CREATE TABLE IF NOT EXISTS client (
    id UUID PRIMARY KEY,
    client_name VARCHAR NOT NULL,
    client_surname VARCHAR NOT NULL,
    birthday DATE NOT NULL,
    gender VARCHAR NOT NULL,
    registration_date DATE NOT NULL,
    address_id UUID NOT NULL REFERENCES address(id)
);
CREATE TABLE IF NOT EXISTS supplier (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    address_id UUID NOT NULL REFERENCES address(id),
    phone_number VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS product (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    price FLOAT NOT NULL,
    available_stock INTEGER NOT NULL,
    last_update_date DATE NOT NULL,
    supplier_id UUID NOT NULL REFERENCES supplier(id),
    image_id UUID REFERENCES image(id)
);
-- Explicitly grant permissions immediately to the newly created tables
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;