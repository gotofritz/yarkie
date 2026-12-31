# installation Specification

## Purpose

Lets someone go from a clone of the repository to a working command, without making a database or
adding packages by hand.

## Requirements

### Requirement: Run with the runtime dependencies only
The installed command SHALL start with only the dependencies the package declares, without those
that are for development.

#### Scenario: Development packages are missing
- **WHEN** the development packages are not installed and the user runs `tools video search`
- **THEN** the command runs, with no error about a missing module

### Requirement: Make the database when there is none
Before it runs a command, the system SHALL make a database with every table, and any missing
folder above it, if the database file is missing or has no tables. It SHALL say on standard error
where the new database is.

#### Scenario: First command after installing
- **WHEN** there is no database and the user runs `tools video search`
- **THEN** the database is made at the configured path, its path is printed on standard error, and the search finds no videos

#### Scenario: Empty file left by an earlier version
- **WHEN** the database file exists but has no tables
- **THEN** the tables are made in it

#### Scenario: First command is in a pipe
- **WHEN** there is no database and several commands start at the same time
- **THEN** one of them makes the database, and none fails because another is making it

#### Scenario: Making it is interrupted
- **WHEN** an error stops the system while it makes the tables
- **THEN** the database is left with no tables, and the next command makes it again

#### Scenario: The database cannot be made
- **WHEN** the configured path cannot be written
- **THEN** the command exits with an error that names the path, and a status that is not zero

### Requirement: Leave an existing database alone
The system SHALL NOT change the tables of a database that has any, even if some are missing.

#### Scenario: Database in use
- **WHEN** the database has tables and videos, and the user runs `tools video search`
- **THEN** its tables and rows are the same as before, and nothing is said about a new database

### Requirement: Later migrations apply to a new database
A database the system makes SHALL record that it is at the latest migration.

#### Scenario: Migrate a new database
- **WHEN** the migrations are run on a database the system has just made
- **THEN** they succeed, and there is nothing left to apply

### Requirement: Find Node.js on the PATH
For downloads, the system SHALL use the `node` that is found on the `PATH`.

#### Scenario: Node.js is not from Homebrew
- **WHEN** `node` is on the `PATH`, in any folder, and the user downloads a video
- **THEN** the downloader uses that `node`
