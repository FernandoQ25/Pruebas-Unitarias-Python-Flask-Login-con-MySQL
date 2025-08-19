class Config:
    SECRET_KEY = 'B!1w8NAt1T^%kvhUI*S^'


class DevelopmentConfig(Config):
    DEBUG = True
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'flask'
    MYSQL_PASSWORD = 'Flask123!'
    MYSQL_DB = 'flask_login'


config = {
    'development': DevelopmentConfig
}
