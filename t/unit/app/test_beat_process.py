from unittest.mock import Mock, patch

import pytest

from celery import beat


class test_EmbeddedBeatProcess:

    def test_process_collects_garbage_before_closing_fds(self, app):
        # Leftover transports close their old fd numbers when collected,
        # which can hit beat's schedule file once the fds are reused.
        # See https://github.com/celery/celery/issues/11319.
        if beat._Process is None:
            pytest.skip('multiprocessing not available')
        process = beat._Process(app)
        process.service = Mock()
        order = []

        with patch('celery.beat.reset_signals'), \
                patch.object(app, 'set_default'), \
                patch.object(app, 'set_current'), \
                patch('celery.beat.gc.collect',
                      side_effect=lambda: order.append('collect')), \
                patch('celery.beat.platforms.close_open_fds',
                      side_effect=lambda *a: order.append('close')):
            process.run()

        assert order == ['collect', 'close']
        process.service.start.assert_called_once_with(embedded_process=True)
