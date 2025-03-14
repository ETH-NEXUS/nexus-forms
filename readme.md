# ETHZ - NEXUS - Forms

This application allows creating and managing forms similar to Google Forms with a few additional features like user account, invites and reviews. 

The live app is running on : [https://forms.nexus.ethz.ch](https://forms.nexus.ethz.ch)

### Core tech:

<img src="https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue"/><img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=green"/><img src="https://img.shields.io/badge/django%20rest-ff1709?style=for-the-badge&logo=django&logoColor=white"/><img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white"/>

<img src="https://img.shields.io/badge/nuxt%20js-00C58E?style=for-the-badge&logo=nuxtdotjs&logoColor=white" /><img src="https://img.shields.io/badge/Vue%20js-35495E?style=for-the-badge&logo=vuedotjs&logoColor=4FC08D" /><img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white"/><img src="https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white"/>

<img src="https://img.shields.io/badge/Docker-2CA5E0?style=for-the-badge&logo=docker&logoColor=white"/><img src="https://img.shields.io/badge/Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white"/>


### Running This Project 🔧

1. Create an `.env` file in the main directory and copy the content of the `.env.TEMPLATE` in it.
2. Adjust the `.env` file values based on your needs and preferences. The values set in this file will be used for configuring different services of the project (e.g. Django settings, database settings and Quasar settings)
3. To make life easier install the [Docker Compose Command-Wrapper (DCC)](https://github.com/ETH-NEXUS/dcc) using `curl -Ls https://raw.githubusercontent.com/ETH-NEXUS/dcc/main/setup.sh | bash`. On mac you may have to add `~/.local/bin` to your `$PATH` env variable in your `.zshrc` or `.bashrc`.
5. Run `dcc up` to start the project and create containers.
6. In a separate terminal navigate to the root project directory and run `dcc sh api` to get into the api container. Then run `python manage.py makemigrations` to create migration files and `python manage.py migrate` to apply the changes.
7. Visit `localhost:8077/admin` and login using the user and password defined in the `.env` file. It can happen that the changes are not immediatelly accepted and you have to shut down your containers and run them again for the admin user to be accepted.
8.  Adjust the `readme.md` at the root of the project to describe your project and provide relevant information for it.


### How do I make vscode detect my installed python packages?
   1. Create python environment: `python -m venv pythonenv` (make sure to name it pythonenv as it is also added to `.gitignore`)
   2. Activate python environment: `source pythonenv/bin/activate`
   3. Install packages in python environment: `pipenv install -r ./api/requirements.dev.txt`
   4. Use python environment in your editor: Open the command palette and run the command `Python: Select Interpreter` and select `pythonenv`.

## URLs

- Frontend: `localhost:8077`
- Admin panel: `localhost:8077/admin`
- API Overview: `localhost:8077/swagger`
- Docs: `localhost:8078`

### Backup and Restore
Backups are created and stored in the `backups` directory using django-dbbackup. 
- To create a database backup run `dcc sh api python manage.py dbbackup` and to restore a backup run `dcc sh api python manage.py dbrestore`.
- To create a media backup run `dcc sh api python manage.py mediabackup` and to restore a media backup run `dcc sh api python manage.py mediarestore`.
- To list all backups run `dcc sh api python manage.py listbackups`.
- To restore a specific backup run `dcc sh api python manage.py dbrestore --backup <backup_name>`
- To restore a specific media backup run `dcc sh api python manage.py mediarestore --backup <backup_name>`

### How to deploy?
TODO: Add deploy instructions.