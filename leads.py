import sqlite3

import click
from flask import current_app, g
from flask.cli import with_appcontext


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'], timeout=10)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource('schema.sql') as schema_file:
        db.executescript(schema_file.read().decode('utf-8'))
    db.commit()


def save_lead(name, email, phone, message):
    db = get_db()
    cursor = db.execute(
        'INSERT INTO leads (name, email, phone, message) VALUES (?, ?, ?, ?)',
        (name, email, phone, message),
    )
    db.commit()
    return cursor.lastrowid


def get_leads(limit=20):
    db = get_db()
    return db.execute(
        'SELECT id, name, email, phone, message, created_at '
        'FROM leads ORDER BY id DESC LIMIT ?',
        (limit,),
    ).fetchall()


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(leads_command)
    with app.app_context():
        init_db()


@click.command('leads')
@click.option('--limit', default=20, show_default=True, type=click.IntRange(1, 200))
@with_appcontext
def leads_command(limit):
    """Показать последние заявки с сайта."""
    rows = get_leads(limit)
    if not rows:
        click.echo('Заявок пока нет.')
        return

    for row in rows:
        click.echo(
            f"#{row['id']} | {row['created_at']} | {row['name']} | "
            f"{row['email']} | {row['phone'] or '—'}"
        )
        click.echo(f"  {row['message']}")
