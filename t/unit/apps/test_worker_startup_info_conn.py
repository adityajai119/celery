from unittest.mock import MagicMock, patch

from celery.apps.worker import Worker


class test_Worker_startup_info_connection:
    """The banner must release the connection made just to read its URI.

    Embedded beat inherits file descriptors from the worker, and a leftover
    transport closing one later can break beat's schedule file.
    See https://github.com/celery/celery/issues/11319.
    """

    def test_startup_info_releases_connection_used_for_conninfo(self, app):
        worker = Worker(app=app, hostname='test@example.com')
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.as_uri.return_value = 'memory://'

        with patch.object(app, 'connection', return_value=connection):
            banner = worker.startup_info()

        connection.__enter__.assert_called_once()
        connection.__exit__.assert_called_once()
        connection.as_uri.assert_called_once_with()
        assert 'memory://' in banner
