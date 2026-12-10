import __main__
import builtins
import sys
import types
import unittest
from unittest.mock import patch

from nwb_explorer import nwb_main


class NotebookWidgetStartupTest(unittest.TestCase):
    def test_widget_library_is_loaded_on_first_use(self):
        nwbfile = object()
        geppetto = unittest.mock.Mock()
        library = types.SimpleNamespace(nwb2widget=unittest.mock.Mock())
        real_import = builtins.__import__
        imports = []

        def track_import(name, *args, **kwargs):
            if name == 'nwbwidgets':
                imports.append(name)
            return real_import(name, *args, **kwargs)

        with patch.object(nwb_main, 'NWBGeppetto', return_value=geppetto), \
                patch.object(__main__, 'nwbfile', nwbfile, create=True), \
                patch.object(__main__, 'nwb2widget', None, create=True), \
                patch.object(__main__, 'show', None, create=True), \
                patch.dict(sys.modules, {'nwbwidgets': library}), \
                patch('builtins.__import__', side_effect=track_import):
            nwb_main.main('example.nwb')
            geppetto.set_nwb_file.assert_called_once_with('example.nwb')
            self.assertEqual(imports, [])
            __main__.show()
            self.assertEqual(imports, ['nwbwidgets'])
            library.nwb2widget.assert_called_once_with(nwbfile)
