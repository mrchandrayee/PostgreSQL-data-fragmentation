FROM postgres:14

# Add any custom configurations if needed
COPY ./init.sql /docker-entrypoint-initdb.d/