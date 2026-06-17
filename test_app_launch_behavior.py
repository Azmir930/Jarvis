import unittest
from unittest.mock import patch

import jarvis


class OpenAppRoutingTests(unittest.TestCase):
    def test_open_website_routes_known_desktop_apps_to_launcher(self):
        with patch.object(jarvis, 'open_application', return_value='Opening notepad.') as mock_open_application:
            result = jarvis.open_website('notepad')

        self.assertEqual(result, 'Opening notepad.')
        mock_open_application.assert_called_once_with('notepad')

    def test_open_application_attempts_generic_launcher_for_unknown_apps(self):
        with patch('jarvis.subprocess.Popen') as mock_popen:
            mock_popen.return_value = None
            result = jarvis.open_application('my custom app')

        self.assertIn('Opening', result)
        self.assertTrue(mock_popen.called)


if __name__ == '__main__':
    unittest.main()
