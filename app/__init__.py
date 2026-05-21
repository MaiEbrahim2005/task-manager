from flask import Flask
from .models import db
from config import config


def create_app(config_name='default'):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    import os
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    from .routes.auth   import auth_bp
    from .routes.tasks  import tasks_bp
    from .routes.groups import groups_bp        # ← groups بدل categories

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(groups_bp)

    with app.app_context():
        db.create_all()

    return app