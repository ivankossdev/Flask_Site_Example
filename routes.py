from flask import (
    Blueprint,
    Response,
    current_app,
    flash,
    redirect,
    render_template,
    url_for,
)

from forms import ContactForm
from leads import save_lead
from notifications import send_lead_notification

bp = Blueprint('main', __name__)


@bp.route('/')
def home():
    return render_template('index.html')


@bp.route('/price')
def price():
    return render_template('price.html')


@bp.route('/work')
def work():
    return render_template('work.html')


@bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.strip()
        phone = (form.phone.data or '').strip()
        message = form.message.data.strip()

        lead_id = save_lead(name, email, phone, message)

        try:
            notified = send_lead_notification(
                name=name,
                email=email,
                phone=phone,
                message=message,
            )
        except Exception:
            current_app.logger.exception(
                'Не удалось отправить уведомление о заявке #%s', lead_id
            )
            notified = False

        if not notified:
            current_app.logger.info(
                'Заявка #%s сохранена; SMTP-уведомление не отправлено', lead_id
            )

        flash('Спасибо! Заявка получена. Свяжемся с вами в рабочее время.', 'success')
        return redirect(url_for('main.contact'), code=303)

    return render_template('contact.html', form=form)


@bp.route('/robots.txt')
def robots():
    sitemap_url = f"{current_app.config['SITE_URL']}/sitemap.xml"
    body = f"User-agent: *\nAllow: /\n\nSitemap: {sitemap_url}\n"
    return Response(body, mimetype='text/plain')


@bp.route('/sitemap.xml')
def sitemap():
    site_url = current_app.config['SITE_URL']
    endpoints = ('home', 'price', 'work', 'contact')
    urls = [f"{site_url}{url_for(f'main.{endpoint}')}" for endpoint in endpoints]
    return Response(
        render_template('sitemap.xml', urls=urls),
        mimetype='application/xml',
    )
