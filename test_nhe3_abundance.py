"""Exercise the first editable NHE3 abundance without running a model."""
import contextlib
import io
from pathlib import Path
import re
import unittest


SOURCE = Path(__file__).with_name("W_PCT_E_Glob.py")
ABUNDANCE = re.compile(r"^([ \t]*nnhe3[ \t]*=[ \t]*)[0-9.eE+-]+", re.M)


def load(code, vintage):
    text, count = re.subn(r"^if2007 = [01]$", "if2007 = " + str(vintage), code, flags=re.M)
    if count != 1:
        raise ValueError("expected one configuration selector")
    values = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(text, str(SOURCE), "exec"), values)
    return {k: v for k, v in values.items() if not k.startswith("__")}


class TestAbundance(unittest.TestCase):
    def test_defaults(self):
        for setting in (0, 1):
            self.assertEqual(load(SOURCE.read_text(), setting)["nnhe3"], 2.75e-9)

    def test_first_edit_reaches_the_loaded_setting(self):
        source = SOURCE.read_text()
        changed, count = ABUNDANCE.subn(lambda m: m.group(1) + "1.375e-9", source, count=1)
        self.assertEqual(count, 1)
        for setting in (1, 0):
            with self.subTest(if2007=setting):
                expected = load(source, setting)
                expected["nnhe3"] = 1.375e-9
                self.assertEqual(load(changed, setting), expected)


if __name__ == "__main__":
    unittest.main()
