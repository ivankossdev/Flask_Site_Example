import pytest

from main import app


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


@pytest.mark.parametrize(
    ('path', 'title'),
    [
        ('/', 'Главная'),
        ('/price', 'Прайс'),
        ('/work', 'Наши работы'),
    ],
)
def test_pages_have_expected_titles(client, path, title):
    response = client.get(path)

    assert response.status_code == 200
    assert f'<title>{title} — MySite</title>' in response.get_data(as_text=True)


def test_home_has_utf8_and_viewport_metadata(client):
    html = client.get('/').get_data(as_text=True)

    assert '<meta charset="utf-8">' in html
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html


def test_missing_page_returns_404(client):
    assert client.get('/missing').status_code == 404


def test_static_css_is_served(client):
    response = client.get('/static/css/style.css')

    assert response.status_code == 200
    assert response.mimetype == 'text/css'


@pytest.mark.parametrize('path', ['/', '/price', '/work'])
def test_pages_have_semantic_landmarks(client, path):
    html = client.get(path).get_data(as_text=True)

    assert '<header class="site-header">' in html
    assert '<nav id="menu"' in html
    assert '<main id="main-content"' in html
    assert '<footer id="footer">' in html
    assert 'class="skip-link"' in html


@pytest.mark.parametrize('path', ['/', '/price', '/work'])
def test_exactly_one_navigation_item_is_current(client, path):
    html = client.get(path).get_data(as_text=True)

    assert html.count('aria-current="page"') == 1


@pytest.mark.parametrize(
    ('path', 'expected_content'),
    [
        ('/', 'Что мы делаем'),
        ('/price', 'Стоимость услуг'),
        ('/work', 'Избранные проекты'),
    ],
)
def test_pages_have_meaningful_content(client, path, expected_content):
    html = client.get(path).get_data(as_text=True)

    assert expected_content in html
    assert 'Lorem ipsum' not in html


def test_price_page_has_accessible_table(client):
    html = client.get('/price').get_data(as_text=True)

    assert '<caption>' in html
    assert 'scope="col"' in html
    assert 'scope="row"' in html


def test_work_page_contains_project_cards(client):
    html = client.get('/work').get_data(as_text=True)

    assert html.count('class="project-card"') == 4


def test_forms_are_marked_as_demo(client):
    html = client.get('/').get_data(as_text=True)

    assert html.count('Демонстрационная форма') == 3
    assert 'type="password"' in html
    assert 'action="#"' not in html
