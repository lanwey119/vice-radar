import concurrent.futures
from datetime import datetime
from pathlib import Path
import sys
import tempfile
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'automind_v8'))
from editorial_gate import CHECKS, reserve, validate


def brief():
    return {
        'brand': 'AUTO MIND', 'format': 'short', 'locale': 'es-ES', 'genre': 'suspense',
        'episode_id': 'am-20261206-fixture', 'duration_seconds': 28,
        'title': 'El pasillo dobló la esquina', 'thumbnail': 'Puertas idénticas a ambos lados',
        'hooks': [{'id': 'a', 'visual': 'El marco se mueve', 'starts_at': 0.5},
                  {'id': 'b', 'visual': 'La luz cae tarde', 'starts_at': 1.5}],
        'selected_hook': 'a',
        'beats': [{'phase': phase, 'start': start, 'visual': visual, 'spoken': ''}
                  for phase, start, visual in [('hook', 0, 'Se mueve el marco'), ('escalation', 3, 'Gira el pasillo'),
                                               ('reveal', 13, 'Reaparece el rótulo'), ('resolution', 23, 'La puerta se abre')]],
        'research': {'sources': [{'url': 'https://example.com/fixture', 'date': '2026-12-01',
                                  'evidence': 'Referencia de prueba sintética'}],
                     'pattern': 'Anomalía, verificación y resultado', 'limits': 'Fixture sin observaciones de audiencia'},
        'assets': [{'name': 'Maqueta', 'rights': 'original', 'evidence': 'Geometría de prueba inventada'}],
        'author': 'fixture-author', 'reviewer': 'fixture-reviewer',
        'checks': {name: {'passed': True, 'evidence': 'Prueba automatizada sintética'} for name in CHECKS},
    }


class PreproductionGate(unittest.TestCase):
    def test_valid_draft_only_authorizes_review_render(self):
        result = validate(brief())
        self.assertEqual(result['status'], 'READY_FOR_REVIEW_RENDER')
        self.assertEqual(result['observed_retention'], 'UNVERIFIED')
        self.assertFalse(result['publication_authorized'])

    def test_hook_and_payoff_must_be_present(self):
        draft = brief()
        draft['hooks'][0]['starts_at'] = 2
        with self.assertRaisesRegex(ValueError, 'segundo 2'):
            validate(draft)
        draft = brief()
        draft['beats'].pop()
        with self.assertRaisesRegex(ValueError, 'resolución'):
            validate(draft)

    def test_independent_check_evidence_is_required(self):
        draft = brief()
        draft['reviewer'] = draft['author']
        with self.assertRaisesRegex(ValueError, 'independiente'):
            validate(draft)
        draft = brief()
        draft['checks']['retention_design']['passed'] = False
        with self.assertRaisesRegex(ValueError, 'retention_design'):
            validate(draft)

    def test_daily_madrid_slot_is_idempotent_for_same_cut(self):
        now = datetime.fromisoformat('2026-12-05T23:15:00+00:00')
        with tempfile.TemporaryDirectory() as folder:
            ledger = Path(folder) / 'slots.sqlite'
            first = reserve(ledger, validate(brief()), now)
            self.assertEqual(first, {'edition': '2026-12-06', 'reservation': 'created'})
            self.assertEqual(reserve(ledger, validate(brief()), now)['reservation'], 'reused')
            with self.assertRaisesRegex(ValueError, 'versión distinta'):
                reserve(ledger, validate({**brief(), 'title': 'Otro corte'}), now)
            with self.assertRaisesRegex(ValueError, 'día local'):
                reserve(ledger, validate({**brief(), 'episode_id': 'am-20261205-otro'}), now)

    def test_two_different_episodes_cannot_reserve_concurrently(self):
        now = datetime.fromisoformat('2026-12-06T09:30:00+01:00')
        with tempfile.TemporaryDirectory() as folder, concurrent.futures.ThreadPoolExecutor(2) as pool:
            ledger = Path(folder) / 'slots.sqlite'
            decisions = [validate({**brief(), 'episode_id': f'am-20261206-fixture-{n}'}) for n in (1, 2)]
            reserved = [pool.submit(reserve, ledger, item, now) for item in decisions]
            done = [item for item in reserved if item.exception() is None]
            failed = [item for item in reserved if item.exception() is not None]
            self.assertEqual((len(done), len(failed)), (1, 1))
            self.assertIsInstance(failed[0].exception(), ValueError)


if __name__ == '__main__':
    unittest.main()
