import os
from flask import Flask
from app.database import init_db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    
    default_db = os.path.join(app.root_path, 'expenses.db')
    app.config.from_mapping(
        SECRET_KEY='tracker-secret-key-prod-override',
        DATABASE=default_db
    )

    if test_config:
        app.config.update(test_config)

    init_db(app.config['DATABASE'])

    from app.routes import bp
    app.register_blueprint(bp)

    return app
