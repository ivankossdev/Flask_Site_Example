import os
from datetime import datetime

from flask import Flask, render_template, request
from flask_wtf.csrf import CSRFError, CSRFProtect

from config import Config
from leads import init_app as init_leads
from routes import bp as main_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    if not app.config['SECRET_KEY']:
        raise RuntimeError(
            'SECRET_KEY не задан. Скопируйте .env.example в .env и укажите '
            'случайное значение.'
        )

    app.config['SITE_URL'] = app.config['SITE_URL'].rstrip('/')
    is_https = app.config['SITE_URL'].startswith('https://')
    app.config['PREFERRED_URL_SCHEME'] = 'https' if is_https else 'http'
    app.config['SESSION_COOKIE_SECURE'] = is_https

    database_path = app.config['DATABASE']
    if not database_path:
        database_path = os.path.join(app.instance_path, 'leads.db')
    elif not os.path.isabs(database_path):
        database_path = os.path.join(app.root_path, database_path)
    app.config['DATABASE'] = database_path
    if database_path != ':memory:':
        os.makedirs(os.path.dirname(database_path), exist_ok=True)

    CSRFProtect(app)
    init_leads(app)
    app.register_blueprint(main_bp)

    @app.context_processor
    def inject_site_data():
        return {
            'site_url': app.config['SITE_URL'],
            'canonical_url': f"{app.config['SITE_URL']}{request.path}",
            'current_year': datetime.now().year,
        }

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'DENY')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.headers.setdefault(
            'Permissions-Policy', 'camera=(), microphone=(), geolocation=()'
        )
        response.headers.setdefault(
            'Content-Security-Policy',
            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
            "script-src 'self'; object-src 'none'; base-uri 'self'; "
            "form-action 'self'; frame-ancestors 'none'",
        )
        if is_https:
            response.headers.setdefault(
                'Strict-Transport-Security', 'max-age=31536000; includeSubDomains'
            )
        if request.endpoint == 'main.contact':
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return render_template(
            'errors/400.html',
            message='Форма устарела. Обновите страницу и попробуйте снова.',
        ), 400

    @app.errorhandler(400)
    def handle_bad_request(error):
        return render_template(
            'errors/400.html',
            message='Некорректный запрос.',
        ), 400

    @app.errorhandler(404)
    def handle_not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def handle_server_error(error):
        return render_template('errors/500.html'), 500

    return app
