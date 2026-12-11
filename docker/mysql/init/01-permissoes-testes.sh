#!/bin/sh
# Executado pelo MySQL só na primeira criação do volume.
# O usuário da aplicação só tem permissão no banco kanban. O
# "python manage.py test" cria um banco chamado test_kanban, então liberamos
# apenas bancos que comecem com "test_".
set -e

mysql -uroot -p"${MYSQL_ROOT_PASSWORD}" <<SQL
GRANT ALL PRIVILEGES ON \`test\\_%\`.* TO '${MYSQL_USER}'@'%';
FLUSH PRIVILEGES;
SQL