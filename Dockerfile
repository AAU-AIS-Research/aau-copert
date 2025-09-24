FROM postgres:14.3
RUN apt-get update\
    && apt-get -y install postgresql-14-pgrouting