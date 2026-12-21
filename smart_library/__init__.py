"""Flask application factory for Smart Library."""

import os

from flask import Flask

from smart_library.database import close_database, init_database
from smart_library.routes.books import books_bp
from smart_library.routes.dashboard import dashboard_bp
from smart_library.routes.loans import loans_bp
from smart_library.routes.members import members_bp


def create_app(test_config=None):
    """Create and configure the Smart Library Flask application."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(
        __name__,
        template_folder=os.path.join(project_root, "templates"),
        static_folder=os.path.join(project_root, "static"),
        instance_path=os.path.join(project_root, "instance"),
    )
    app.config.from_mapping(
        SECRET_KEY="dev-only-change-me",
        DATABASE=os.path.join(app.instance_path, "library.db"),
    )

    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    app.teardown_appcontext(close_database)

    with app.app_context():
        init_database()

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(loans_bp)
    return app
