"""Validate an AUTO MIND V8 Short and reserve its Madrid calendar date before rendering."""

import argparse
import hashlib
import json
import math
import re
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from news_to_video import contains_paused_topic


CHECKS = ('hook', 'script', 'title', 'retention_design', 'originality_and_rights')
PHASES = ('hook', 'escalation', 'reveal', 'resolution')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def finite_number(value):
    return type(value) in (float, int) and math.isfinite(value)


def validate(brief):
    require(isinstance(brief, dict), 'El brief debe ser un objeto JSON.')
    require((brief.get('brand'), brief.get('format'), brief.get('locale')) == ('AUTO MIND', 'short', 'es-ES'),
            'Se espera un Short de AUTO MIND en es-ES.')
    require(brief.get('genre') in ('terror', 'suspense', 'ficcion_3d'), 'Género fuera del alcance editorial.')
    require(not contains_paused_topic(brief), 'GTA queda fuera de producción.')
    episode = brief.get('episode_id')
    require(isinstance(episode, str) and re.fullmatch(r'am-[0-9]{8}-[a-z0-9]+(?:-[a-z0-9]+)*', episode),
            'ID esperado am-AAAAMMDD-nombre.')

    title = brief.get('title')
    thumbnail = brief.get('thumbnail')
    require(has_text(title) and len(title.strip()) <= 100 and has_text(thumbnail),
            'Falta el título o la descripción de portada, o el título excede 100 caracteres.')
    duration = brief.get('duration_seconds')
    require(finite_number(duration) and 25 <= duration <= 45, 'Duración de Short prevista entre 25 y 45 s.')

    hooks = brief.get('hooks')
    require(isinstance(hooks, list) and len(hooks) >= 2 and all(
        isinstance(hook, dict) and has_text(hook.get('id')) and has_text(hook.get('visual'))
        for hook in hooks
    ), 'Documenta al menos dos ganchos con acción visible.')
    require(len({hook['id'] for hook in hooks}) == len(hooks), 'Los ID de gancho deben ser distintos.')
    selected = next((hook for hook in hooks if hook['id'] == brief.get('selected_hook')), None)
    require(selected is not None, 'Elige un gancho documentado.')
    opening = selected.get('starts_at')
    require(finite_number(opening) and 0 <= opening < 2, 'El gancho visual debe empezar antes del segundo 2.')

    beats = brief.get('beats')
    require(isinstance(beats, list) and all(isinstance(beat, dict) for beat in beats), 'Falta el guion por planos.')
    require(tuple(beat.get('phase') for beat in beats) == PHASES, 'Guion esperado con apertura, escalada, giro y resolución.')
    times = [beat.get('start') for beat in beats]
    require(all(finite_number(time) for time in times) and times[0] == 0
            and all(a < b for a, b in zip(times, times[1:])) and opening < times[1] and times[-1] < duration
            and all(has_text(beat.get('visual')) and isinstance(beat.get('spoken'), str) for beat in beats),
            'Cada plano necesita cronología coherente, acción visible y un campo de voz que puede estar vacío.')

    research = brief.get('research')
    require(isinstance(research, dict) and has_text(research.get('pattern')) and has_text(research.get('limits')),
            'Registra la estructura estudiada y los límites de datos.')
    sources = research.get('sources')
    require(isinstance(sources, list) and bool(sources), 'Registra las fuentes del análisis de tendencias.')
    for source in sources:
        require(isinstance(source, dict) and has_text(source.get('url')) and has_text(source.get('date'))
                and has_text(source.get('evidence')), 'Cada señal necesita enlace, fecha y evidencia.')
        url = urlsplit(source['url'])
        require(url.scheme == 'https' and url.hostname and not url.username and not url.password,
                'Se espera una URL HTTPS pública para cada fuente de referencia.')

    assets = brief.get('assets')
    require(isinstance(assets, list) and bool(assets) and all(
        isinstance(asset, dict) and has_text(asset.get('name')) and asset.get('rights') in ('original', 'authorized')
        and has_text(asset.get('evidence')) for asset in assets
    ), 'Documenta el origen de cada activo propio o autorizado.')
    author, reviewer = brief.get('author'), brief.get('reviewer')
    require(has_text(author) and has_text(reviewer) and reviewer.strip().casefold() != author.strip().casefold(),
            'El control previo debe identificar un autor y un revisor independiente.')
    checks = brief.get('checks')
    require(isinstance(checks, dict), 'Faltan los resultados del control editorial.')
    for name in CHECKS:
        check = checks.get(name)
        require(isinstance(check, dict) and check.get('passed') is True and has_text(check.get('evidence')),
                f'Control editorial pendiente o bloqueado: {name}.')

    digest = hashlib.sha256(json.dumps(brief, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return {'status': 'READY_FOR_REVIEW_RENDER', 'episode_id': episode, 'brief_sha256': digest,
            'observed_retention': 'UNVERIFIED', 'publication_authorized': False}


def reserve(ledger, decision, now=None):
    madrid = ZoneInfo('Europe/Madrid')
    local_day = (now or datetime.now(madrid)).astimezone(madrid).date()
    episode = decision['episode_id']
    require(episode.split('-')[1] == local_day.strftime('%Y%m%d'), 'El ID debe corresponder al día local de Madrid.')
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(ledger, timeout=10)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS daily_slot ('
                   'edition TEXT PRIMARY KEY, episode TEXT NOT NULL, brief_sha TEXT NOT NULL)')
        existing = db.execute('SELECT episode, brief_sha FROM daily_slot WHERE edition = ?',
                              (local_day.isoformat(),)).fetchone()
        cut = (episode, decision['brief_sha256'])
        if existing is None:
            db.execute('INSERT INTO daily_slot VALUES (?, ?, ?)', (local_day.isoformat(), *cut))
        else:
            require(existing == cut, 'Ya hay un episodio o una versión distinta reservada para este día.')
    return {'edition': local_day.isoformat(), 'reservation': 'reused' if existing else 'created'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('brief', type=Path)
    parser.add_argument('--reserve', type=Path, metavar='PRIVATE_SQLITE')
    args = parser.parse_args()
    try:
        report = validate(json.loads(args.brief.read_text(encoding='utf-8')))
        if args.reserve is not None:
            report.update(reserve(args.reserve, report))
    except (OSError, ValueError, sqlite3.Error, KeyError) as err:
        print(json.dumps({'status': 'BLOCK', 'error': str(err), 'publication_authorized': False}, ensure_ascii=False))
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
