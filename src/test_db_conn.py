from flask import Flask
from flask_mysqldb import MySQL

app = Flask(__name__)
app.config.update(
    MYSQL_HOST='localhost',
    MYSQL_USER='flask',
    MYSQL_PASSWORD='Flask123!',
    MYSQL_DB='flask_login'
)

mysql = MySQL(app)
with app.app_context():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) FROM `user`;")
    print("OK, filas en user:", cur.fetchone()[0])
    cur.close()


