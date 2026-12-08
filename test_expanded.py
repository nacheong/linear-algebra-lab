"""Independent constraints for source problems, expanded tasks, and their graders."""
import re
import unittest

import sympy as s

from answers import Answer, NAMES, equal
from assignment_bank import CATALOG
from expanded import EXPANDED, elimination
from questions import SKILLS, generate


def first_integer_matrix(prompt):
    body = re.search(r"\\begin\{matrix\}(.*?)\\end\{matrix\}", prompt)[1]
    return s.Matrix([[int(value.strip()) for value in row.split("&")] for row in body.split(r"\\")])


class ExpandedQuestions(unittest.TestCase):
    def test_original_bank_is_complete_reproducible_and_gradable(self):
        self.assertEqual(len(CATALOG), 61)
        self.assertEqual([sum(v["assignment"]==a for v in CATALOG.values()) for a in range(1,7)],
                         [11,12,10,7,11,10])
        for code, record in CATALOG.items():
            with self.subTest(code=code):
                one = generate(record["key"], -code)
                two = generate(record["key"], -code)
                self.assertEqual(one[0], two[0])
                self.assertEqual([p.public() for p in one[1]], [p.public() for p in two[1]])
                for part in one[1]:
                    self.assertIn(part.skill, SKILLS)
                    self.assertTrue(part.equations and part.strategy and part.first and part.steps)
                    self.assertTrue(part.answer.check(part.answer.example()), (code,part.prompt))
                    self.assertTrue(all(k in SKILLS for k in part.used))
                    if part.options:
                        self.assertEqual(sum(part.solution(v)["correct"] is True for v in part.options), 1)
        with self.assertRaises(ValueError):
            generate("rref", -602)

    def test_source_answers_against_supplied_answer_sheets(self):
        # Numeric reference answers are from the source sheets, independent of the generators.
        references = {
            103: [s.Matrix([6,-20,-14])],
            109: [s.Integer(12),s.Integer(100),s.Integer(-1)],
            201: [s.Matrix([[-s.Rational(44,10),s.Rational(2,10)],[s.Rational(3,10),-s.Rational(39,10)]])],
            206: [s.Matrix([-5,s.Rational(1,2),-s.Rational(11,2)])],
            207: [s.Matrix([[1,-2],[0,6]])],
            208: [s.Matrix([[1,0],[5,1]])],
            209: [s.Integer(48)],
            211: [s.Matrix([4,3,12]),s.Matrix([-s.Rational(12,5),s.Rational(3,2),-12,0])],
            301: [s.Matrix([2,16,0])],
            302: [s.Integer(-2),s.Integer(108)],
            303: [s.Integer(12),s.Integer(-756),s.Integer(-28),s.Integer(49)],
            304: [s.Matrix([18,-10,17])],
            401: [s.Matrix([s.Rational(1,10),s.Rational(2,3),0])],
            402: [s.Rational(39,400),s.Rational(2,21)],
            403: [44+117*s.I,-s.Rational(5,41)-s.Rational(45,41)*s.I,s.Rational(17,130)-s.Rational(19,130)*s.I],
            406: [1+9*s.sqrt(30)/20*s.I],
            407: [s.Matrix([-5,-8,8])],
            501: [s.Matrix([-10,23,17])],
            503: [s.Matrix([s.Rational(12,17),-s.Rational(12,17),-s.Rational(16,17)])],
            504: [s.Matrix([s.Rational(8,3),s.Rational(7,3)])],
            508: [s.Matrix([8,56]),s.Matrix([-2,s.Rational(1,7)]),s.Matrix([4,s.Rational(1,343)])],
            602: [s.Matrix([2,1,4])],
            604: [s.Matrix([-s.Rational(20,33),s.Rational(7,33),-s.Rational(36,33),s.Rational(2,33)])],
            608: [s.Integer(110)],
            610: [s.Integer(3),s.Integer(1)],
        }
        for code, expected in references.items():
            _, parts = generate(CATALOG[code]["key"], -code)
            for part, answer in zip(parts, expected, strict=True):
                self.assertTrue(equal(part.answer.value, answer), code)

    def test_full_gram_schmidt_preserves_span_and_orthonormality(self):
        shapes = set()
        for seed in range(24):
            _, (part,) = generate("gram_full", seed)
            U = first_integer_matrix(part.prompt)
            Q = part.answer.value
            shapes.add(U.shape)
            self.assertTrue(equal(Q.T*Q,s.eye(U.cols)))
            self.assertEqual(U.row_join(Q).rank(), U.cols)
            # Each successive Gram–Schmidt output uses only the corresponding prefix.
            for j in range(1,U.cols+1):
                self.assertEqual(U[:,:j].row_join(Q[:,:j]).rank(),j)
        self.assertEqual(shapes,{(3,3),(4,3),(4,4)})

    def test_projection_decomposition_checks_all_spanning_directions(self):
        for seed in range(24):
            intro, parts = generate("projection_full", seed)
            U = first_integer_matrix(intro)
            projected, residual = (part.answer.value for part in parts)
            self.assertTrue(equal(U.T*residual,s.zeros(U.cols,1)))
            self.assertEqual(U.row_join(projected).rank(), U.cols)
            # Recover the target from its displayed coordinates, rather than a cached answer.
            target = first_integer_matrix(intro[intro.index("and let"):])
            self.assertTrue(equal(projected+residual,target))
            self.assertNotEqual(U[:,0].dot(U[:,1]),0)

    def test_basis_extension_and_original_subset_constraints(self):
        for seed in range(12):
            _, (part,) = generate("basis_extend", seed)
            answer=part.answer
            self.assertTrue(answer.check(answer.example()))
            extra=answer.value*2
            alternate=Answer(extra,"basis_extension",answer.context).example()
            self.assertTrue(answer.check(alternate))
            bad=answer.value.copy(); bad[:,0]=answer.context[:,0]
            self.assertFalse(answer.check(Answer(bad,"basis_extension",answer.context).example()))
            _, parts = generate("basis_extract", seed)
            answer=parts[0].answer
            self.assertTrue(answer.check(Answer(answer.value[:,::-1],"basis_subset",answer.context).example()))
            self.assertFalse(answer.check(Answer(answer.value*17,"basis_subset",answer.context).example()))
            self.assertTrue(equal(answer.value*parts[1].answer.value,
                                  answer.context[:,next(j for j in range(4) if j not in answer.context.rref()[1])]))

    def test_multiple_parameters_cannot_be_omitted_or_collapsed(self):
        counts=set()
        for seed in range(12):
            _, (part,) = generate("wide_solve",seed)
            answer=part.answer; A,b=answer.context
            counts.add(A.cols-A.rank())
            self.assertTrue(answer.check(answer.example()))
            particular=answer.value.subs({symbol:0 for symbol in answer.value.free_symbols})
            self.assertFalse(answer.check(Answer(particular,"vector").example()))
            collapsed=answer.value.subs({NAMES["u"]:NAMES["t"],NAMES["v"]:NAMES["t"]})
            self.assertFalse(answer.check(Answer(collapsed,"vector").example()))
        self.assertEqual(counts,{2,3})

    def test_row_operation_trace_reaches_rref(self):
        for A in [s.Matrix([[0,2,1],[3,1,4]]),s.Matrix([[1,2,3],[2,4,6]]),s.zeros(2,3)]:
            reduced,steps=elimination(A)
            self.assertTrue(equal(reduced,A.rref()[0]))
            self.assertTrue(steps)


if __name__ == "__main__":
    unittest.main()
