"""Seed sweeps and independent constraints for generated answers."""
from concurrent.futures import ProcessPoolExecutor
import os
import re
import unittest

import sympy as s

from questions import CONCEPT_SKILLS, SKILLS, generate
from answers import NAMES, equal


def sweep(key):
    variants=set()
    for seed in range(int(os.environ.get("LAB_TEST_SEEDS","240"))):
        level=2+seed%4
        intro,parts=generate(key,seed,level,seed%8==0)
        variants.add((intro,tuple((p.prompt,frozenset(p.options) if key in CONCEPT_SKILLS else None) for p in parts)))
        for part in parts:
            ans=part.answer
            assert part.equations and part.steps and part.first, (key,seed)
            assert ans.kind=="proof" or ans.check(ans.example()) is True, (key,seed,ans.kind,ans.example())
            assert all(k in SKILLS for k in part.used), (key,seed,part.used)
            if part.options:
                assert len(part.options)>=2 and len(set(part.options))==len(part.options), (key,seed,part.options)
                assert sum(bool(part.solution(v)["correct"]) for v in part.options)==1, (key,seed,part.options)
            if ans.kind=="eigenvector":
                assert ans.check(",".join(map(str,3*ans.value)))
                assert not ans.check(",".join("0" for _ in ans.value))
            elif ans.kind in ("basis","orthonormal"):
                assert ans.check(";".join(",".join(map(str,-ans.value[:,j])) for j in reversed(range(ans.value.cols))))
            elif ans.kind=="affine":
                t=NAMES["t"]
                # Reparameterize without collapsing t into another existing free variable.
                assert ans.check(",".join(map(str,ans.value.subs(t,2*t+1))))
            elif ans.kind=="diagonal":
                alt=ans.value[:,::-1]
                assert ans.check(";".join(",".join(map(str,row)) for row in alt.tolist()))
            elif ans.kind=="set" and key=="polar":
                assert all(equal(v**len(ans.value),ans.value[0]**len(ans.value)) for v in ans.value)
                assert not ans.check(",".join(map(str,ans.value[:-1])))
            elif part.skill=="steady":
                assert sum(ans.value)==1 and all(v>=0 for v in ans.value)
    assert len(variants)>1, key


class Generators(unittest.TestCase):
    def test_seed_sweeps(self):
        with ProcessPoolExecutor(max_workers=4) as workers:
            list(workers.map(sweep,SKILLS))

    def test_concept_matrix_and_vector_choices(self):
        def matrix(rendered):
            body = re.search(r"\\begin\{matrix\}(.*?)\\end\{matrix\}", rendered)[1]
            return s.Matrix([[int(x) for x in row.split("&")] for row in body.split(r"\\")])

        checked_vectors=0
        for seed in range(240):
            _,(question,)=generate("quick_rref",seed)
            valid=[option for option in question.options if matrix(option).rref()[0]==matrix(option)]
            self.assertEqual(valid,[question.answer.shown()])
            _,(question,)=generate("quick_orthogonal",seed)
            if "Which vector is orthogonal to" in question.prompt:
                u=matrix(question.prompt)
                valid=[option for option in question.options if u.dot(matrix(option))==0]
                self.assertEqual(valid,[question.answer.shown()])
                checked_vectors+=1
        self.assertGreater(checked_vectors,0)

    def test_graph_is_acyclic(self):
        def visit(key,ancestors):
            self.assertNotIn(key,ancestors)
            for prereq in SKILLS[key]["prereqs"]:
                visit(prereq,ancestors|{key})
        for key in SKILLS:
            visit(key,set())

    def test_reproducibility(self):
        for key in SKILLS:
            a,b=generate(key,1783,4,True),generate(key,1783,4,True)
            self.assertEqual(a[0],b[0])
            self.assertEqual([p.public() for p in a[1]],[p.public() for p in b[1]])


if __name__=="__main__":
    unittest.main()
