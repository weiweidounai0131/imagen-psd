import argparse
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/imagen-psd/scripts/photocraft_setup.py'
spec = importlib.util.spec_from_file_location('photocraft_setup', SCRIPT)
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

class SetupTests(unittest.TestCase):
    def test_windows_candidates_cover_user_and_machine_installs(self):
        app, cli = setup.candidates('Windows', {'LOCALAPPDATA': r'C:\用户\Example\Local', 'ProgramFiles': r'C:\Program Files'}, 'unused')
        self.assertIn(r'C:\用户\Example\Local\Programs\ArtCraft\PhotoCraft\photocraft-cli.exe', cli)
        self.assertIn(r'C:\Program Files\ArtCraft\PhotoCraft\PhotoCraft.exe', app)
    def test_override_missing_does_not_fall_back(self):
        with patch.object(setup.shutil, 'which', return_value='/bin/sh'):
            self.assertIsNone(setup.resolve_file('/not-a-real-file', None, None, ['/bin/sh'], 'sh'))
    def test_wrong_version_stops_before_start(self):
        with tempfile.TemporaryDirectory() as d:
            app, cli = Path(d)/'app', Path(d)/'cli'
            app.touch(); cli.touch()
            args = argparse.Namespace(app=str(app), cli=str(cli), config=str(Path(d)/'none'))
            with patch.object(setup.platform, 'system', return_value='Darwin'), patch.object(setup, 'version', side_effect=['0.23.1','0.23.0']):
                self.assertEqual(setup.inspect(args)['status'], 'version_mismatch')
    def test_missing_program_provides_official_install(self):
        with tempfile.TemporaryDirectory() as d, patch.object(setup.platform, 'system', return_value='Darwin'), patch.object(setup, 'candidates', return_value=([], [])), patch.object(setup.shutil, 'which', return_value=None), patch.dict(setup.os.environ, {'PHOTOCRAFT_APP':'', 'PHOTOCRAFT_CLI':''}):
            r = setup.inspect(argparse.Namespace(app=None, cli=None, config=str(Path(d)/'none')))
            self.assertEqual(r['status'], 'missing')
            self.assertTrue(r['install_url'].startswith('https://github.com/storytold/photocraft/'))
    def test_windows_acl_has_only_user_and_system_grants(self):
        result = MagicMock(returncode=0)
        with patch.object(setup.platform, 'system', return_value='Windows'), patch.object(setup, 'run_text', return_value='"example","S-1-5-21-123"'), patch.object(setup.subprocess, 'run', return_value=result) as run:
            d = setup.secure_directory()
            try:
                command = run.call_args.args[0]
                self.assertIn('/inheritance:r', command)
                self.assertIn('*S-1-5-21-123:(OI)(CI)F', command)
                self.assertIn('*S-1-5-18:(OI)(CI)F', command)
            finally:
                setup.shutil.rmtree(d)
    def test_windows_acl_failure_stops(self):
        with patch.object(setup.platform, 'system', return_value='Windows'), patch.object(setup, 'run_text', return_value='"bad"'):
            with self.assertRaises(RuntimeError): setup.secure_directory()
    def test_invalid_config_stops(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'config.json'; p.write_text('bad')
            with patch.object(setup.platform, 'system', return_value='Darwin'):
                self.assertEqual(setup.inspect(argparse.Namespace(app=None, cli=None, config=str(p)))['status'], 'invalid_config')
    def test_missing_roots_stop_before_launch(self):
        with patch.object(setup.subprocess, 'Popen') as popen:
            with self.assertRaises(ValueError): setup.start(argparse.Namespace(read_root='/not-real-input',write_root='/not-real-output'), {})
            popen.assert_not_called()
    def test_default_config_prefers_imagen_psd_and_falls_back_to_legacy(self):
        with tempfile.TemporaryDirectory() as d:
            legacy = Path(d) / 'Library' / 'Application Support' / 'photocraft-layered-rebuild' / 'config.json'
            legacy.parent.mkdir(parents=True)
            legacy.write_text('{}', encoding='utf-8')
            self.assertEqual(setup.default_config('Darwin', {}, d), legacy)
            primary = Path(d) / 'Library' / 'Application Support' / 'imagen-psd' / 'config.json'
            primary.parent.mkdir(parents=True)
            primary.write_text('{}', encoding='utf-8')
            self.assertEqual(setup.default_config('Darwin', {}, d), primary)
    def test_inspect_reports_missing_pillow_dependency(self):
        with tempfile.TemporaryDirectory() as d, patch.object(setup.platform, 'system', return_value='Darwin'), patch.object(setup, 'candidates', return_value=([], [])), patch.object(setup.shutil, 'which', return_value=None), patch.object(setup, 'check_dependencies', return_value={'python': '3.12.0', 'python_ok': True, 'pillow': False}), patch.dict(setup.os.environ, {'PHOTOCRAFT_APP':'', 'PHOTOCRAFT_CLI':''}):
            r = setup.inspect(argparse.Namespace(app=None, cli=None, config=str(Path(d)/'none'), install_deps=False))
            self.assertEqual(r['missing_python_deps'], ['Pillow'])
            self.assertIn('pip install Pillow', r['install_deps_command'])
    def test_install_deps_flag_invokes_pip_when_pillow_missing(self):
        ok_proc = MagicMock(returncode=0, stdout='Successfully installed Pillow')
        with tempfile.TemporaryDirectory() as d, patch.object(setup.platform, 'system', return_value='Darwin'), patch.object(setup, 'candidates', return_value=([], [])), patch.object(setup.shutil, 'which', return_value=None), patch.object(setup, 'check_dependencies', side_effect=[{'python': '3.12.0', 'python_ok': True, 'pillow': False}, {'python': '3.12.0', 'python_ok': True, 'pillow': True}]), patch.object(setup.subprocess, 'run', return_value=ok_proc) as run, patch.dict(setup.os.environ, {'PHOTOCRAFT_APP':'', 'PHOTOCRAFT_CLI':''}):
            r = setup.inspect(argparse.Namespace(app=None, cli=None, config=str(Path(d)/'none'), install_deps=True))
            self.assertEqual(r['dependencies']['auto_installed'], ['Pillow'])
            self.assertIn('Pillow', run.call_args.args[0])

if __name__ == '__main__': unittest.main()
