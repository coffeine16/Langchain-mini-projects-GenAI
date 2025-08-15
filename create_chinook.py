import sqlite3
import os

DB_FILE = "chinook.db"

# Delete old DB if it exists
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

# Connect to the database (this will create it)
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE artists (
    ArtistId INTEGER PRIMARY KEY,
    Name NVARCHAR(120)
);""")

cursor.execute("""
CREATE TABLE albums (
    AlbumId INTEGER PRIMARY KEY,
    Title NVARCHAR(160) NOT NULL,
    ArtistId INTEGER NOT NULL,
    FOREIGN KEY (ArtistId) REFERENCES artists (ArtistId)
);""")

cursor.execute("""
CREATE TABLE tracks (
    TrackId INTEGER PRIMARY KEY,
    Name NVARCHAR(200) NOT NULL,
    AlbumId INTEGER,
    MediaTypeId INTEGER NOT NULL,
    GenreId INTEGER,
    Composer NVARCHAR(220),
    Milliseconds INTEGER NOT NULL,
    Bytes INTEGER,
    UnitPrice NUMERIC(10, 2) NOT NULL,
    FOREIGN KEY (AlbumId) REFERENCES albums (AlbumId)
);""")

cursor.execute("""
CREATE TABLE customers (
    CustomerId INTEGER PRIMARY KEY,
    FirstName NVARCHAR(40) NOT NULL,
    LastName NVARCHAR(20) NOT NULL,
    Company NVARCHAR(80),
    Address NVARCHAR(70),
    City NVARCHAR(40),
    State NVARCHAR(40),
    Country NVARCHAR(40),
    PostalCode NVARCHAR(10),
    Phone NVARCHAR(24),
    Fax NVARCHAR(24),
    Email NVARCHAR(60) NOT NULL,
    SupportRepId INTEGER
);""")

cursor.execute("""
CREATE TABLE invoices (
    InvoiceId INTEGER PRIMARY KEY,
    CustomerId INTEGER NOT NULL,
    InvoiceDate DATETIME NOT NULL,
    BillingAddress NVARCHAR(70),
    BillingCity NVARCHAR(40),
    BillingState NVARCHAR(40),
    BillingCountry NVARCHAR(40),
    BillingPostalCode NVARCHAR(10),
    Total NUMERIC(10, 2) NOT NULL,
    FOREIGN KEY (CustomerId) REFERENCES customers (CustomerId)
);""")

# Insert sample data
artists_data = [
    (1, 'AC/DC'), (2, 'Accept'), (3, 'Aerosmith'), (4, 'Alanis Morissette'), (5, 'Alice In Chains'),
    (6, 'Antônio Carlos Jobim'), (7, 'Apocalyptica'), (8, 'Audioslave'), (9, 'BackBeat'), (10, 'Black Label Society'),
    (11, 'Black Sabbath'), (12, 'Body Count'), (13, 'Bruce Dickinson'), (14, 'Buddy Guy'), (15, 'Caetano Veloso'),
    (16, 'Chico Buarque'), (17, 'Chico Science & Nação Zumbi'), (18, 'Cidade Negra'), (19, 'Cláudio Zoli'),
    (20, 'Various Artists'), (21, 'Led Zeppelin'), (22, 'Frank Zappa & Captain Beefheart'), (50, 'Metallica'),
    (51, 'Queen'), (52, 'Kiss'), (58, 'Deep Purple'), (59, 'Santana'), (81, 'Aretha Franklin'), (90, 'Iron Maiden')
]

albums_data = [
    (1, 'For Those About To Rock We Salute You', 1), (2, 'Balls to the Wall', 2), (3, 'Restless and Wild', 2),
    (4, 'Let There Be Rock', 1), (5, 'Big Ones', 3), (6, 'Jagged Little Pill', 4), (7, 'Facelift', 5),
    (34, 'Master of Puppets', 50), (45, 'Physical Graffiti', 21), (73, 'Unplugged', 52), (141, 'News of the World', 51)
]

customers_data = [
    (1, 'Luís', 'Gonçalves', 'Embraer - Empresa Brasileira de Aeronáutica S.A.', 'Av. Brigadeiro Faria Lima, 2170', 'São José dos Campos', 'SP', 'Brazil', '12227-000', '+55 (12) 3923-5555', '+55 (12) 3923-5566', 'luisg@embraer.com.br', 3),
    (2, 'Leonie', 'Köhler', None, 'Theodor-Heuss-Straße 34', 'Stuttgart', None, 'Germany', '70174', '+49 0711 2842222', None, 'leonekohler@surfeu.de', 5),
    (3, 'François', 'Tremblay', None, '1498 rue Bélanger', 'Montréal', 'QC', 'Canada', 'H2G 1A7', '+1 (514) 721-4711', None, 'ftremblay@gmail.com', 3),
    (10, 'Eduardo', 'Martins', 'Woodstock Discos', 'Rua Dr. Falcão Filho, 155', 'São Paulo', 'SP', 'Brazil', '01007-010', '+55 (11) 3033-5446', '+55 (11) 3033-4564', 'eduardo@woodstock.com.br', 4),
    (15, 'Jennifer', 'Peterson', 'Rogers Canada', '700 W Pender St', 'Vancouver', 'BC', 'Canada', 'V6C 1G8', '+1 (604) 688-2255', '+1 (604) 688-8756', 'jenniferp@rogers.ca', 3)
]

invoices_data = [
    (1, 2, '2025-08-12 00:00:00', 'Theodor-Heuss-Straße 34', 'Stuttgart', None, 'Germany', '70174', 1.98),
    (2, 4, '2025-08-12 00:00:00', 'Ullevålsveien 14', 'Oslo', None, 'Norway', '0171', 3.96),
    (3, 8, '2025-08-12 00:00:00', 'Grétrystraat 63', 'Brussels', None, 'Belgium', '1000', 5.94),
    (20, 10, '2025-08-13 00:00:00', 'Rua Dr. Falcão Filho, 155', 'São Paulo', 'SP', 'Brazil', '01007-010', 8.91),
    (25, 1, '2025-08-13 00:00:00', 'Av. Brigadeiro Faria Lima, 2170', 'São José dos Campos', 'SP', 'Brazil', '12227-000', 13.86)
]

cursor.executemany("INSERT INTO artists (ArtistId, Name) VALUES (?, ?)", artists_data)
cursor.executemany("INSERT INTO albums (AlbumId, Title, ArtistId) VALUES (?, ?, ?)", albums_data)
cursor.executemany("INSERT INTO customers (CustomerId, FirstName, LastName, Company, Address, City, State, Country, PostalCode, Phone, Fax, Email, SupportRepId) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", customers_data)
cursor.executemany("INSERT INTO invoices (InvoiceId, CustomerId, InvoiceDate, BillingAddress, BillingCity, BillingState, BillingCountry, BillingPostalCode, Total) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", invoices_data)

conn.commit()
conn.close()

print(f"Database '{DB_FILE}' created successfully.")