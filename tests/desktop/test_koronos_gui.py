import ast
import pathlib
import unittest

SOURCE = pathlib.Path(__file__).resolve().parents[2] / "desktop" / "koronos_gui.py"

class KoronosGuiContractTests(unittest.TestCase):
    def test_gui_source_compiles(self):
        ast.parse(SOURCE.read_text(encoding="utf-8"))

    def test_process_launch_uses_argument_vector_without_shell(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("subprocess.run(", source)
        self.assertIn("[binary, *args]", source)
        self.assertIn("check=False", source)
        self.assertNotIn("shell=True", source)
        self.assertIn("subprocess.Popen(command", source)
        self.assertIn("start_new_session=(os.name == \"posix\")", source)
        self.assertIn("os.killpg(proc.pid, signal.SIGTERM)", source)
        self.assertIn("threading.Thread(", source)
        self.assertIn("def stop_process(self)", source)
        self.assertIn("Stop launched process tree", source)

if __name__ == "__main__":
    unittest.main()
