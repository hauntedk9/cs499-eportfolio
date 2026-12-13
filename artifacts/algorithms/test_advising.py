"""End-to-end CLI regression tests for the enhanced CS 300 artifact."""
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent

class AdvisingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = ROOT / "advising_test_binary"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-pedantic", str(ROOT / "ProjectTwo_ENHANCED.cpp"), "-o", str(cls.binary)], check=True)

    @classmethod
    def tearDownClass(cls):
        if cls.binary.exists(): cls.binary.unlink()

    def run_menu(self, csv, extra):
        commands = f"1\n{csv}\n{extra}\n9\n"
        return subprocess.run([str(self.binary)], cwd=ROOT, input=commands, text=True, capture_output=True, check=True).stdout

    def test_transitive_prerequisites(self):
        out=self.run_menu('sample_courses.csv','4\nCS400')
        self.assertIn('All prerequisites for CS400', out)
        for id in ['CS100','CS200','CS250','CS300']: self.assertIn(id, out)

    def test_topological_order(self):
        out=self.run_menu('sample_courses.csv','5')
        self.assertIn('Valid course order:', out)
        ordering=out.split('Valid course order:',1)[1]
        self.assertLess(ordering.index('CS100,'),ordering.index('CS200,'))
        self.assertLess(ordering.index('CS200,'),ordering.index('CS300,'))
        self.assertLess(ordering.index('CS300,'),ordering.index('CS400,'))

    def test_cycle(self): self.assertIn('Prerequisite cycle detected',self.run_menu('sample_cycle.csv','5'))
    def test_missing(self): self.assertIn('Missing prerequisite CS999',self.run_menu('sample_missing.csv','5'))
    def test_disconnected_graphs(self):
        out=self.run_menu('sample_disconnected.csv','5')
        self.assertIn('Valid course order:',out)
        ordered=out.split('Valid course order:',1)[1]
        self.assertLess(ordered.index('CS100,'),ordered.index('CS200,'))
        self.assertLess(ordered.index('MAT100,'),ordered.index('MAT200,'))

    def test_repeated_prerequisite_not_double_counted(self):
        out=self.run_menu('sample_duplicate_prerequisites.csv','5')
        self.assertIn('Valid course order:',out)
        self.assertLess(out.index('CS100, Intro'),out.index('CS200, Advanced'))

    def test_unknown_course_handling(self):
        self.assertIn('Unknown course: CS999',self.run_menu('sample_courses.csv','4\nCS999'))

    def test_original_course_display(self): self.assertIn('CS400, Capstone',self.run_menu('sample_courses.csv','3\nCS400'))

if __name__ == '__main__': unittest.main()
