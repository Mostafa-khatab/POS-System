# Spare Parts POS (SparePartsPOS)

A lightweight point-of-sale (POS) application for spare parts shops. This repository contains the source code, utilities, and build scripts used to run and package the application on Windows.

## Quick setup

1. Create and activate a Python virtual environment (PowerShell):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

## Running the app (development)

Common entry points:

- Run the default/simple app:

  ```powershell
  python run_app.py
  ```

- Run the PyQt5 variant:

  ```powershell
  python run_app_pyqt5.py
  ```

- Run the standalone entry (used by packaged builds):

  ```powershell
  python main_standalone.py
  ```

## Build / Distribution

This repository includes several helper scripts and PyInstaller spec files to create Windows executables. Key files:

- `create_exe.py`, `create_exe.bat`, `build_exe.py`
- `SparePartsPOS.spec`, `SparePartsPOS_32bit.spec`, and other spec variants

Typical build (example):

```powershell
python create_exe.py
```

See `MANUAL_BUILD_STEPS.md`, `SOLUTION_32BIT.md`, and other docs for detailed packaging instructions.

## Database

The app uses an SQLite database file named `pos_data.sqlite3` located at the repository root in many distributions. This file often contains local/sample data and should not be tracked in Git for developer machines.

To stop tracking the local database (if currently tracked):

```powershell
git rm --cached "pos_data.sqlite3"
git commit -m "Stop tracking local database"
```

If `pos_data.sqlite3` is intended as sample data for the project, keep it tracked and ignore the above step.

## Tests

Run the automated tests with pytest:

```powershell
python -m pytest -q
```

There are multiple test files in the repository covering DB migrations, imports, search, login, and invoice behaviors.

## Troubleshooting

- Missing Qt/GUI errors: ensure you installed the correct GUI dependencies (PyQt5 or PySide2) listed in `requirements.txt`.
- Packaging failures: check PyInstaller warnings in the build output and the `.spec` files included in the repo for hooks and data files.
- Database schema problems: see `database_schema.sql` and migration helpers like `verify_migration.py`.

## Contributing

Small contributors are welcome. Suggested workflow:

1. Create a branch for your change.
2. Add tests for any behavior changes.
3. Open a pull request describing the change and which scripts/docs you updated.

## License

Proprietary — check with the repository owner for licensing details.
