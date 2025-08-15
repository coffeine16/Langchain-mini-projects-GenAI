import sqlite3
import os

DB_FILE = "movie_rating.db"

# Delete old DB if it exists
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

# SQL commands are now inside the script
sql_script = """
/* Create the schema for our tables */
CREATE TABLE Movie(mID int primary key, title text, year int, director text);
CREATE TABLE Reviewer(rID int primary key, name text);

/* Corrected CREATE TABLE statement for Rating */
CREATE TABLE Rating(
    rID int,
    mID int,
    stars int,
    ratingDate date,
    FOREIGN KEY (rID) REFERENCES Reviewer(rID),
    FOREIGN KEY (mID) REFERENCES Movie(mID)
);

/* Populate the tables with our data */
INSERT INTO Movie values(101, 'Gone with the Wind', 1939, 'Victor Fleming');
INSERT INTO Movie values(102, 'Star Wars', 1977, 'George Lucas');
INSERT INTO Movie values(103, 'The Sound of Music', 1965, 'Robert Wise');
INSERT INTO Movie values(104, 'E.T.', 1982, 'Steven Spielberg');
INSERT INTO Movie values(105, 'Titanic', 1997, 'James Cameron');
INSERT INTO Movie values(106, 'Snow White', 1937, null);
INSERT INTO Movie values(107, 'Avatar', 2009, 'James Cameron');
INSERT INTO Movie values(108, 'Raiders of the Lost Ark', 1981, 'Steven Spielberg');

INSERT INTO Reviewer values(201, 'Sarah Martinez');
INSERT INTO Reviewer values(202, 'Daniel Lewis');
INSERT INTO Reviewer values(203, 'Brittany Harris');
INSERT INTO Reviewer values(204, 'Mike Anderson');
INSERT INTO Reviewer values(205, 'Chris Jackson');
INSERT INTO Reviewer values(206, 'Elizabeth Thomas');
INSERT INTO Reviewer values(207, 'James Cameron');
INSERT INTO Reviewer values(208, 'Ashley White');

INSERT INTO Rating values(201, 101, 2, '2011-01-22');
INSERT INTO Rating values(201, 101, 4, '2011-01-27');
INSERT INTO Rating values(202, 106, 4, null);
INSERT INTO Rating values(203, 103, 2, '2011-01-20');
INSERT INTO Rating values(203, 108, 4, '2011-01-12');
INSERT INTO Rating values(203, 108, 2, '2011-01-30');
INSERT INTO Rating values(204, 101, 3, '2011-01-09');
INSERT INTO Rating values(205, 103, 3, '2011-01-27');
INSERT INTO Rating values(205, 104, 2, '2011-01-22');
INSERT INTO Rating values(205, 108, 4, null);
INSERT INTO Rating values(206, 107, 3, '2011-01-15');
INSERT INTO Rating values(206, 106, 5, '2011-01-19');
INSERT INTO Rating values(207, 107, 5, '2011-01-20');
INSERT INTO Rating values(208, 104, 3, '2011-01-02');
"""

# Connect to the database and execute the script
try:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.executescript(sql_script)
    conn.commit()
    conn.close()
    print(f"Database '{DB_FILE}' created successfully.")
except Exception as e:
    print(f"An error occurred: {e}")