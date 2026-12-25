import re
import sqlite3

import pytest

from app import create_app
from notifications import send_lead_notification

PAGES = [
    ('/', 'Главная', 'Сайты, в которых легко разобраться'),
    ('/price', 'Прайс', 'Стоимость услуг'),
    ('/work', 'Наши работы', 'Избранные проекты'),
    ('/contact', 'Контакты', 'Обсудим ваш проект'),
]


@pytest.fixture()
def app(tmp_path):
    return create_app(
        {
            'TESTING': True,
            'SECRET_KEY': 'test-secret-key',
            'SITE_URL': 'http://example.test',
            'DATABASE': str(tmp_path / 'leads.db'),
            'SMTP_HOST': '',
            'LEAD_EMAIL_TO': '',
        }
    )


@pytest.fixture()
def client(app):
    return app.test_client()


def get_csrf_token(client):
    html = client.get('/contact').get_data(as_text=True)
    match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html)
    assert match is not None
    return match.group(1)


def get_leads(app):
    connection = sqlite3.connect(app.config['DATABASE'])
    try:
        return connection.execute(
            'SELECT name, email, phone, message FROM leads ORDER BY id'
        ).fetchall()
    finally:
        connection.close()


def post_contact(client, **overrides):
    data = {
        'csrf_token': get_csrf_token(client),
        'name': 'Иван Петров',
        'email': 'ivan@example.com',
        'phone': '+7 900 000-00-00',
        'message': 'Нужен лендинг для нового продукта.',
    }
    data.update(overrides)
    return client.post('/contact', data=data, follow_redirects=True)


@pytest.mark.parametrize(('path', 'title', 'heading'), PAGES)
def test_pages_have_title_and_single_h1(client, path, title, heading):
    response = client.get(path)
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert f'<title>{title} — MySite</title>' in html
    assert len(re.findall(r'<h1(?:\s[^>]*)?>', html)) == 1
    assert f'<h1>{heading}</h1>' in html


def test_app_requires_secret_key(tmp_path):
    with pytest.raises(RuntimeError, match='SECRET_KEY'):
        create_app(
            {
                'TESTING': True,
                'SECRET_KEY': '',
                'SITE_URL': 'http://example.test',
                'DATABASE': str(tmp_path / 'leads.db'),
            }
        )


def test_home_has_utf8_and_viewport_metadata(client):
    html = client.get('/').get_data(as_text=True)

    assert '<meta charset="utf-8">' in html
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html


def test_missing_page_returns_custom_404(client):
    response = client.get('/missing')
    html = response.get_data(as_text=True)

    assert response.status_code == 404
    assert 'Страница не найдена' in html
    assert '<meta name="robots" content="noindex">' in html
    assert 'rel="canonical"' not in html
    assert 'property="og:url"' not in html


def test_static_css_is_served(client):
    response = client.get('/static/css/style.css')

    assert response.status_code == 200
    assert response.mimetype == 'text/css'


@pytest.mark.parametrize('path', ['/', '/price', '/work', '/contact'])
def test_pages_have_semantic_landmarks(client, path):
    html = client.get(path).get_data(as_text=True)

    assert '<header class="site-header">' in html
    assert '<nav id="menu"' in html
    assert '<main id="main-content"' in html
    assert '<footer id="footer">' in html
    assert 'class="skip-link"' in html


@pytest.mark.parametrize('path', ['/', '/price', '/work', '/contact'])
def test_exactly_one_navigation_item_is_current(client, path):
    html = client.get(path).get_data(as_text=True)

    assert html.count('aria-current="page"') == 1


@pytest.mark.parametrize(
    ('path', 'expected_content'),
    [
        ('/', 'Что мы делаем'),
        ('/price', 'Стоимость услуг'),
        ('/work', 'Избранные проекты'),
        ('/contact', 'Отправить заявку'),
    ],
)
def test_pages_have_meaningful_content(client, path, expected_content):
    html = client.get(path).get_data(as_text=True)

    assert expected_content in html
    assert 'Lorem ipsum' not in html


def test_demo_forms_and_search_were_removed(client):
    html = client.get('/').get_data(as_text=True)

    assert 'Демонстрационная форма' not in html
    assert 'id="searchform"' not in html


def test_price_page_has_accessible_table(client):
    html = client.get('/price').get_data(as_text=True)

    assert '<caption>' in html
    assert 'scope="col"' in html
    assert 'scope="row"' in html


def test_work_page_contains_project_cards(client):
    html = client.get('/work').get_data(as_text=True)

    assert html.count('class="project-card"') == 4


@pytest.mark.parametrize('path', ['/', '/price', '/work', '/contact'])
def test_public_pages_are_indexable(client, path):
    html = client.get(path).get_data(as_text=True)

    assert '<meta name="robots" content="index, follow">' in html
    assert '<meta name="robots" content="noindex">' not in html


def test_meta_descriptions_are_unique(client):
    descriptions = set()
    for path, _, _ in PAGES:
        html = client.get(path).get_data(as_text=True)
        match = re.search(r'<meta name="description" content="([^"]+)">', html)
        assert match is not None
        descriptions.add(match.group(1))

    assert len(descriptions) == len(PAGES)


@pytest.mark.parametrize(
    ('path', 'canonical'),
    [
        ('/', 'http://example.test/'),
        ('/price', 'http://example.test/price'),
        ('/work', 'http://example.test/work'),
        ('/contact', 'http://example.test/contact'),
    ],
)
def test_pages_have_canonical_urls(client, path, canonical):
    html = client.get(path).get_data(as_text=True)

    assert f'<link rel="canonical" href="{canonical}">' in html


def test_home_has_canonical_and_social_metadata(client):
    html = client.get('/').get_data(as_text=True)

    assert '<link rel="canonical" href="http://example.test/">' in html
    assert '<meta property="og:type" content="website">' in html
    assert '<meta property="og:url" content="http://example.test/">' in html
    assert '<meta property="og:title" content="Главная — MySite">' in html
    assert '<meta property="og:image" content="http://example.test/static/images/og-image.png">' in html
    assert '<meta name="twitter:card" content="summary_large_image">' in html
    assert '<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">' in html


def test_social_image_and_favicon_are_served(client):
    og_image = client.get('/static/images/og-image.png')
    favicon = client.get('/static/favicon.svg')

    assert og_image.status_code == 200
    assert og_image.mimetype == 'image/png'
    assert favicon.status_code == 200
    assert favicon.mimetype == 'image/svg+xml'


def test_robots_txt_points_to_sitemap(client):
    response = client.get('/robots.txt')
    text = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == 'text/plain'
    assert 'User-agent: *' in text
    assert 'Allow: /' in text
    assert 'Sitemap: http://example.test/sitemap.xml' in text


def test_sitemap_contains_all_public_pages(client):
    response = client.get('/sitemap.xml')
    text = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == 'application/xml'
    for path, _, _ in PAGES:
        assert f'<loc>http://example.test{path}</loc>' in text


def test_security_headers_are_present(client):
    response = client.get('/')
    headers = response.headers

    assert headers['X-Content-Type-Options'] == 'nosniff'
    assert headers['X-Frame-Options'] == 'DENY'
    assert headers['Referrer-Policy'] == 'strict-origin-when-cross-origin'
    assert headers['Permissions-Policy'] == 'camera=(), microphone=(), geolocation=()'
    assert "default-src 'self'" in headers['Content-Security-Policy']
    assert "frame-ancestors 'none'" in headers['Content-Security-Policy']
    assert "form-action 'self'" in headers['Content-Security-Policy']
    assert 'Strict-Transport-Security' not in headers
    assert 'Cache-Control' not in headers


def test_hsts_and_secure_cookies_are_enabled_for_https_site(tmp_path):
    https_app = create_app(
        {
            'TESTING': True,
            'SECRET_KEY': 'test-secret-key',
            'SITE_URL': 'https://example.test',
            'DATABASE': str(tmp_path / 'leads.db'),
            'SMTP_HOST': '',
            'LEAD_EMAIL_TO': '',
        }
    )

    response = https_app.test_client().get('/')

    assert response.headers['Strict-Transport-Security'] == (
        'max-age=31536000; includeSubDomains'
    )
    assert https_app.config['SESSION_COOKIE_SECURE'] is True


def test_contact_page_contains_form(client):
    response = client.get('/contact')
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.headers['Cache-Control'] == 'no-store'
    assert '<form class="contact-form"' in html
    assert 'name="csrf_token"' in html
    for field in ('name', 'email', 'phone', 'message'):
        assert f'name="{field}"' in html


def test_contact_form_saves_lead(app, client):
    response = post_contact(client)
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Заявка получена' in html
    assert get_leads(app) == [
        (
            'Иван Петров',
            'ivan@example.com',
            '+7 900 000-00-00',
            'Нужен лендинг для нового продукта.',
        )
    ]


def test_contact_form_does_not_save_invalid_email(app, client):
    response = post_contact(client, email='not-an-email')
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Укажите корректный email.' in html
    assert get_leads(app) == []


def test_contact_form_requires_csrf_token(app, client):
    response = client.post(
        '/contact',
        data={
            'name': 'Иван Петров',
            'email': 'ivan@example.com',
            'message': 'Нужен лендинг для нового продукта.',
        },
    )
    html = response.get_data(as_text=True)

    assert response.status_code == 400
    assert 'Ошибка запроса' in html
    assert 'Форма устарела' in html
    assert get_leads(app) == []


def test_contact_form_survives_notification_failure(monkeypatch, app, client):
    calls = []

    def fail_notification(**kwargs):
        calls.append(kwargs)
        raise RuntimeError('SMTP is unavailable')

    monkeypatch.setattr('routes.send_lead_notification', fail_notification)

    response = post_contact(client)
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'Заявка получена' in html
    assert len(calls) == 1
    assert calls[0]['email'] == 'ivan@example.com'
    assert get_leads(app) == [
        (
            'Иван Петров',
            'ivan@example.com',
            '+7 900 000-00-00',
            'Нужен лендинг для нового продукта.',
        )
    ]


def test_smtp_notification_is_optional(app):
    with app.app_context():
        assert send_lead_notification(
            name='Иван Петров',
            email='ivan@example.com',
            phone='',
            message='Нужен лендинг.',
        ) is False


def test_smtp_notification_sends_message(monkeypatch, app):
    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=None, context=None):
            self.host = host
            self.port = port
            self.tls_started = False
            self.login_credentials = None

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def ehlo(self):
            return None

        def starttls(self, context=None):
            self.tls_started = True

        def login(self, username, password):
            self.login_credentials = (username, password)

        def send_message(self, message):
            sent_messages.append(message)

    monkeypatch.setattr('notifications.smtplib.SMTP', FakeSMTP)
    app.config.update(
        SMTP_HOST='smtp.example.com',
        SMTP_PORT=587,
        SMTP_USERNAME='user',
        SMTP_PASSWORD='password',
        SMTP_USE_TLS=True,
        SMTP_USE_SSL=False,
        LEAD_EMAIL_FROM='no-reply@example.com',
        LEAD_EMAIL_TO='studio@example.com',
    )

    with app.app_context():
        sent = send_lead_notification(
            name='Иван Петров',
            email='ivan@example.com',
            phone='+7 900 000-00-00',
            message='Нужен лендинг.',
        )

    assert sent is True
    assert len(sent_messages) == 1
    message = sent_messages[0]
    assert message['To'] == 'studio@example.com'
    assert message['Reply-To'] == 'ivan@example.com'
    assert message['Subject'] == 'Новая заявка с сайта MySite'
    assert 'Нужен лендинг.' in message.get_content()


def test_leads_cli_lists_saved_leads(app, client):
    post_contact(client)

    result = app.test_cli_runner().invoke(args=['leads'])

    assert result.exit_code == 0
    assert 'Иван Петров' in result.output
    assert 'ivan@example.com' in result.output
