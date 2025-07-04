FROM python:3.11-bookworm
ARG DCC_ENV=dev
# Optimise python and debian in docker
ENV PYTHONUNBUFFERED 1
ENV PIP_BREAK_SYSTEM_PACKAGES 1
ENV PIP_DISABLE_PIP_VERSION_CHECK 1
ENV DEBIAN_FRONTEND noninteractive

# Create the required directories
RUN mkdir -p /app
RUN mkdir -p /vol/web/media
RUN mkdir -p /vol/web/static
RUN mkdir -p /vol/backups

# Update the package cache
RUN apt-get update --fix-missing

# Install PostgreSQL client
RUN apt-get install -y postgresql-client

# Install cron
RUN apt-get install -y cron

# Set working directory
WORKDIR /app

# Copy the backup wrapper script
COPY ./app/backup_wrapper.sh /usr/local/bin/backup_wrapper.sh
RUN chmod +x /usr/local/bin/backup_wrapper.sh

# Set up environment variables for cron and create the cron job
RUN echo "PATH=/usr/local/bin:/bin:/usr/bin" > /etc/cron.d/dbbackup_cron \
    && echo "0 * * * * root /usr/local/bin/backup_wrapper.sh dbbackup >> /var/log/cron.log 2>&1" >> /etc/cron.d/dbbackup_cron \
    && echo "5 * * * * root /usr/local/bin/backup_wrapper.sh mediabackup >> /var/log/cron.log 2>&1" >> /etc/cron.d/dbbackup_cron \
    && echo "" >> /etc/cron.d/dbbackup_cron

# Give execution rights on the cron job file
RUN chmod 0644 /etc/cron.d/dbbackup_cron

# Apply cron job
RUN crontab /etc/cron.d/dbbackup_cron

# Create log file
RUN touch /var/log/cron.log

# Cleanup
RUN apt-get clean && rm -rf /var/lib/apt/lists/*

# Update pip
RUN pip install --upgrade pip

# Global python requirements
COPY ./requirements.dev.txt /
COPY ./requirements.txt /

RUN if [ "$DCC_ENV" = "dev" ]; then \
    pip install -r /requirements.dev.txt; \
else \
    pip install -r /requirements.txt; \
fi