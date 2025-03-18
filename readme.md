# ETHZ - NEXUS - Forms

This application allows creating and managing forms similar to Google Forms with a few additional features like user accounts, invites, and reviews.

The live app is running on: [https://forms.nexus.ethz.ch](https://forms.nexus.ethz.ch)

## Core Tech:

<img src="https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue"/><img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=green"/><img src="https://img.shields.io/badge/django%20rest-ff1709?style=for-the-badge&logo=django&logoColor=white"/><img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white"/>

<img src="https://img.shields.io/badge/nuxt%20js-00C58E?style=for-the-badge&logo=nuxtdotjs&logoColor=white" /><img src="https://img.shields.io/badge/Vue%20js-35495E?style=for-the-badge&logo=vuedotjs&logoColor=4FC08D" /><img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white"/><img src="https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white"/>

<img src="https://img.shields.io/badge/Docker-2CA5E0?style=for-the-badge&logo=docker&logoColor=white"/><img src="https://img.shields.io/badge/Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white"/>

## Running This Project 🔧

To set up and run this project, follow these steps:

1. **Environment Setup:**
   - Create an `.env` file in the main directory and copy the content of the `.env.TEMPLATE` into it.
   - Adjust the `.env` file values based on your needs and preferences. These values configure different services of the project (e.g., Django settings, database settings, and Quasar settings).

2. **Install Docker Compose Command-Wrapper (DCC):**
   - Install DCC using:
     ```bash
     curl -Ls https://raw.githubusercontent.com/ETH-NEXUS/dcc/main/setup.sh | bash
     ```
   - On macOS, you may need to add `~/.local/bin` to your `$PATH` environment variable in your `.zshrc` or `.bashrc`.

3. **Start the Project:**
   - Run `dcc up` to start the project and create containers.

4. **Database Migrations:**
   - In a separate terminal, navigate to the root project directory and run `dcc sh api` to get into the API container.
   - Execute:
     ```bash
     python manage.py makemigrations
     python manage.py migrate
     ```
   - This creates migration files and applies the changes.

5. **Access the Admin Panel:**
   - Visit `localhost:8077/admin` and log in using the user and password defined in the `.env` file.
   - If changes are not immediately accepted, you may need to shut down your containers and run them again for the admin user to be accepted.

6. **Documentation:**
   - Adjust the `readme.md` at the root of the project to describe your project and provide relevant information.

## Python Environment Setup

To make VSCode detect your installed Python packages:

1. Create a Python environment:
   ```bash
   python -m venv pythonenv
   ```
   (Make sure to name it `pythonenv` as it is also added to `.gitignore`.)

2. Activate the Python environment:
   ```bash
   source pythonenv/bin/activate
   ```

3. Install packages in the Python environment:
   ```bash
   pipenv install -r ./api/requirements.dev.txt
   ```

4. Use the Python environment in your editor:
   - Open the command palette and run the command `Python: Select Interpreter` and select `pythonenv`.

## URLs

- **Frontend:** `localhost:8077`
- **Admin Panel:** `localhost:8077/admin`
- **API Overview:** `localhost:8077/swagger`
- **Docs:** `localhost:8078`

## Backup and Restore

Backups are created and stored in the `backups` directory using `django-dbbackup`.

- **Create a Database Backup:**
  ```bash
  dcc sh api python manage.py dbbackup
  ```
- **Restore a Database Backup:**
  ```bash
  dcc sh api python manage.py dbrestore
  ```
- **Create a Media Backup:**
  ```bash
  dcc sh api python manage.py mediabackup
  ```
- **Restore a Media Backup:**
  ```bash
  dcc sh api python manage.py mediarestore
  ```
- **List All Backups:**
  ```bash
  dcc sh api python manage.py listbackups
  ```
- **Restore a Specific Backup:**
  ```bash
  dcc sh api python manage.py dbrestore --backup <backup_name>
  ```
- **Restore a Specific Media Backup:**
  ```bash
  dcc sh api python manage.py mediarestore --backup <backup_name>
  ```
