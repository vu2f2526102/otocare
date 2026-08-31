-- Drop tables if they exist (for development)
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS availability;
DROP TABLE IF EXISTS services;
DROP TABLE IF EXISTS service_centers;
DROP TABLE IF EXISTS users;

-- Users table (for all roles: customer, service_center, admin)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('customer', 'service_center', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service center profiles (links to a user with role='service_center')
CREATE TABLE service_centers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT,
    description TEXT,
    opening_time TIME,
    closing_time TIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Services offered by a service center
CREATE TABLE services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    center_id INTEGER NOT NULL,
    name TEXT NOT NULL,                -- e.g., 'Oil Change', 'Tire Repair'
    price REAL,
    duration_minutes INTEGER,
    FOREIGN KEY (center_id) REFERENCES service_centers(id) ON DELETE CASCADE
);

-- Availability slots (date + time range) that a center can offer
CREATE TABLE availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    center_id INTEGER NOT NULL,
    date TEXT NOT NULL,                -- 'YYYY-MM-DD'
    start_time TIME NOT NULL,          -- 'HH:MM'
    end_time TIME NOT NULL,            -- 'HH:MM'
    is_available INTEGER DEFAULT 1,    -- 1 = open, 0 = blocked by center (e.g., holiday)
    FOREIGN KEY (center_id) REFERENCES service_centers(id) ON DELETE CASCADE
);

-- Bookings (appointments)
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    center_id INTEGER NOT NULL,
    availability_id INTEGER NOT NULL,
    service_id INTEGER,                -- optional, can be selected
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'completed', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES users(id),
    FOREIGN KEY (center_id) REFERENCES service_centers(id),
    FOREIGN KEY (availability_id) REFERENCES availability(id),
    FOREIGN KEY (service_id) REFERENCES services(id)
);

-- Reviews (only after completed booking)
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE,   -- one review per booking
    customer_id INTEGER NOT NULL,
    center_id INTEGER NOT NULL,
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id),
    FOREIGN KEY (customer_id) REFERENCES users(id),
    FOREIGN KEY (center_id) REFERENCES service_centers(id)
);

-- Indexes for faster lookups
CREATE INDEX idx_service_centers_user ON service_centers(user_id);
CREATE INDEX idx_services_center ON services(center_id);
CREATE INDEX idx_availability_center_date ON availability(center_id, date);
CREATE INDEX idx_bookings_customer ON bookings(customer_id);
CREATE INDEX idx_bookings_center ON bookings(center_id);
CREATE INDEX idx_bookings_availability ON bookings(availability_id);
CREATE INDEX idx_reviews_center ON reviews(center_id);
