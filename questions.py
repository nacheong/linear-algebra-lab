"""Deterministic question templates with part-level evidence."""
import csv
from dataclasses import dataclass, field
from pathlib import Path
from random import Random

import sympy as s

from answers import Answer, T, X, equal, latex as L, math as M

from concepts import concept

ROOT = Path(__file__).resolve().parent
SKILLS = {}
with (ROOT / "syllabus.tsv").open(encoding="utf-8-sig") as file:
    for row in csv.reader((line for line in file if line.strip() and not line.startswith("#")), delimiter="|"):
        k, topic, title, section, source, difficulty, weight, minutes, prereqs = row
        SKILLS[k] = dict(id=k, topic=topic, title=title, section=section, source=source,
                        difficulty=int(difficulty), weight=int(weight), minutes=int(minutes),
                        prereqs=prereqs.split(",") if prereqs else [])


METHOD_SKILLS = frozenset(key for key in SKILLS if key.startswith("step_"))
RECOGNITION_SKILLS = frozenset(key for key in SKILLS if key.startswith("quick_"))
CONCEPT_SKILLS = METHOD_SKILLS | RECOGNITION_SKILLS


@dataclass
class Part:
    skill: str
    prompt: str
    answer: Answer
    equations: str
    strategy: str
    first: str
    steps: list
    mistake: str
    used: tuple = ()
    options: list = field(default_factory=list)

    @property
    def conceptual(self):
        return self.answer.kind in ("text","proof") and self.skill not in ("hill","matlab")

    def public(self):
        return dict(prompt=self.prompt, placeholder=self.answer.placeholder,
                    options=self.options, manual=self.answer.kind == "proof")

    def solution(self, value):
        result = value == self.answer.shown() if value and self.options else self.answer.check(value)
        return dict(skill=self.skill, answer=self.answer.shown(), steps=self.steps, correct=result,
                    principle=self.equations, mistake=self.mistake)


def p(k, prompt, value, eq, strategy, first, steps, mistake, *, kind="scalar", context=None,
      display="", used=(), choices=()):
    return Part(k,prompt,Answer(value,kind,context,display),eq,strategy,first,steps,mistake,used,list(choices))


def tf(k, prompt, truth, eq, reason, first, mistake):
    return p(k,prompt+" True or false? Justify your choice.", "True" if truth else "False",eq,
             "Check the hypotheses or look for a counterexample.",first,[reason],mistake,kind="text",
             choices=["True","False"])


def nz(r):
    return r.choice([-4,-3,-2,-1,1,2,3,4])


def mat(r, n, m):
    return s.Matrix(n,m,[r.randint(-3,3) for _ in range(n*m)])


def vec(r,n=3):
    return mat(r,n,1)


def unimodular(r,n):
    A = s.eye(n)
    for _ in range(n+1):
        i,j = r.sample(range(n),2)
        A[i,:] += r.choice([-1,1])*A[j,:]
    return A


def systems(k,r):
    a,b,c = [nz(r) for _ in range(3)]
    if k == "shape":
        n,m,l = r.sample(range(2,8),3)
        return p(k,f"Let $A$ be ${n}\\times{m}$ and $B$ be ${l}\\times{m}$. What is the size of $AB^T$?",
                 f"{n}×{l}",r"$(n\times m)(m\times \ell)\to n\times\ell$.","Transpose B first.",
                 "Compare the inner dimensions.",
                 [f"$B^T$ has ${m}$ rows and ${l}$ columns.",f"The outer dimensions give ${n}\\times{l}$."],
                 "A transpose exchanges rows and columns.",kind="text",choices=[f"{m}×{l}",f"{n}×{m}",f"{l}×{n}","Undefined"])
    if k in ("classify","rref","solve"):
        tag = r.randrange(2 if k=="solve" else 3)
        A = unimodular(r,3)*s.Matrix([[1,a,0],[0,1,b],[0,0,int(tag==0)]])
        B = A*vec(r)
        if tag==2:
            B += next(s.eye(3)[:,i] for i in range(3) if A.row_join(s.eye(3)[:,i]).rank()==3)
        aug = A.row_join(B)
        R,piv = aug.rref()
        eq = r"$\operatorname{rank} A=\operatorname{rank}[A\mid b]$ for consistency."
        steps = [f"Normalize pivots in columns {', '.join(str(i+1) for i in piv)} and clear their columns.",f"This gives {M(R)}."]
        if k=="rref":
            return p(k,f"Find the reduced row echelon form of {M(aug)}.",R,"Use elementary row operations.",
                     "Work left to right. Clear above and below each pivot.","Find the leftmost nonzero pivot column.",
                     steps,"Each pivot in RREF is the only nonzero entry in its column.",kind="matrix")
        if k=="classify":
            options = ["Unique solution","Infinitely many solutions","No solution"]
            return p(k,f"Classify $Ax=b$ for $[A\\mid b]={L(aug)}$.",options[tag],eq,"Compare coefficient and augmented pivots.",
                     "Check the last column for a pivot.",steps+["A last-column pivot means no solution. Otherwise count free variables."],
                     "A zero coefficient row is only inconsistent when its right-hand side is nonzero.",kind="text",choices=options)
        x = A.gauss_jordan_solve(B)[0].subs(s.Symbol("tau0"),T)
        return p(k,f"Solve $Ax=b$ for $[A\\mid b]={L(aug)}$. Give the full solution set.",x,eq,
                 "Assign a parameter to any free variable.","Read the pivot equations from the reduced system.",
                 steps+[f"Read off {M(x)} using $t$ for any free variable."],
                 "One example fails to describe a solution family.",kind="affine",context=(A,B),used=("rref","classify"))
    if k=="matrix":
        A,B,C = mat(r,3,2),mat(r,2,2),mat(r,3,2)
        return p(k,f"Compute $AB^T-C$ for $A={L(A)}, B={L(B)}, C={L(C)}$.",A*B.T-C,
                 r"$(AB)_{ij}=\sum_\ell A_{i\ell}B_{\ell j}$.","Transpose, multiply, then subtract.",
                 "Use the first row of B as the first column of its transpose.",
                 [f"The transpose is {M(B.T)}.",f"The product is {M(A*B.T)}. Subtract C entrywise."],
                 "Use row–column products, not entrywise multiplication.",kind="matrix")
    if k=="inverse":
        A=unimodular(r,3)*s.diag(a,1,1)
        i,j=r.randrange(3),r.randrange(3)
        return p(k,f"Find entry $({i+1},{j+1})$ of $A^{{-1}}$ for $A={L(A)}$.",A.inv()[i,j],
                 r"$(A^{-1})_{ij}=C_{ji}/\det A$.","Use the transposed cofactor.",
                 f"Delete row {j+1} and column {i+1}.",
                 [f"The signed cofactor is {M(A.cofactor(j,i))}.",f"Divide by $\\det A={A.det()}$."],
                 "Swap cofactor indices. An alternative is to solve $Ax=e_j$ and take entry i.")
    if k=="elementary":
        n=r.choice([2,3,4])
        i,j=r.sample(range(n),2)
        E=s.eye(n)
        E[i,j]=a
        return p(k,f"Find the elementary matrix for $R_{{{i+1}}}\\leftarrow R_{{{i+1}}}+({a})R_{{{j+1}}}$ on {n} rows.",
                 E,"$B=EA$.","Apply the row operation to the identity.",f"Start with $I_{n}$.",
                 [f"Add {a} times row {j+1} to row {i+1}.",f"The matrix is {M(E)}."],
                 "Left multiplication performs row operations.",kind="matrix")
    if k=="identity":
        mode=r.randrange(3)
        if mode==0:
            return p(k,f"Assume $A^3=0$. What is the coefficient of $A^2$ in the degree-two geometric sum for $(I-({a})A)^{{-1}}$?",
                     a*a,"$(I-X)(I+X+X^2)=I-X^3$.","Multiply the finite geometric sum.","Set $X=cA$.",
                     [f"Set $X=({a})A$. Then $X^3=0$.",f"The inverse is $I+X+X^2$, so the requested coefficient is {a*a}."],
                     "The square coefficient is positive.")
        n=r.randint(2,7)
        if mode==1:
            return tf(k,f"For any idempotent ${n}\\times{n}$ matrix $A$, $I-A$ is idempotent.",True,
                      "$(I-A)^2=I-2A+A^2$.","Substitute $A^2=A$ in the expansion.","Square the proposed matrix.",
                      "Idempotence means $A^2=A$.")
        return tf(k,f"For symmetric ${n}\\times{n}$ matrices $A,B$, the product $AB$ is always symmetric.",False,
                  "$(AB)^T=BA$ for symmetric factors.",
                  r"Take $A=\mathrm{diag}(1,0)$ and $B=\begin{pmatrix}0&1\\1&0\end{pmatrix}$. Then $AB\ne BA$. Embed these blocks in larger matrices.",
                  "Try a diagonal matrix and a matrix that swaps coordinates.","Symmetry does not imply commutativity.")
    if k=="invertible":
        n=r.randint(2,7)
        claim,truth,reason=r.choice([
            ("$Ax=0$ has only the zero solution",True,"Trivial null space forces full column rank."),
            ("its rows are independent",True,"A square matrix of full row rank is invertible."),
            ("$0$ is an eigenvalue",False,"The identity is invertible and lacks a zero eigenvalue."),
            ("all entries are nonzero",False,"The all-ones matrix is singular for these sizes.")])
        return tf(k,f"For an ${n}\\times{n}$ matrix, invertibility is equivalent to this condition: {claim}.",
                  truth,r"$A$ invertible $\iff \operatorname{rank} A=n$.",reason,
                  "Translate the condition into a statement about rank or try a counterexample.","Check that the matrix is square.")
    if k=="determinant":
        A=s.Matrix([[a,0,b],[0,c,0],[b,a,a]])
        return p(k,f"Compute $\\det A$ for $A={L(A)}$.",A.det(),r"$\det A=\sum_j a_{ij}(-1)^{i+j}\det M_{ij}$.",
                 "Expand along the row with two zeros.","The entry in row 2, column 2 is the only contribution.",
                 [f"The minor is {M(A.minor_submatrix(1,1))}.",f"Its determinant is {A.minor(1,1)}. Multiply by {c}."],
                 "Account for cofactor signs.")
    if k=="detlaws":
        if r.randrange(2):
            n=r.choice([2,3,4])
            return p(k,f"Let $A$ be ${n}\\times{n}$ with $\\det A={a}$. Find $\\det(({b})A^{{-T}})$.",
                     s.Rational(b**n,a),r"$\det(cA)=c^n\det A$ and $\det A^{-1}=1/\det A$.",
                     "Handle transpose, inversion, and scaling separately.","The transpose preserves determinant.",
                     [f"The inverse transpose has determinant {M(s.Rational(1,a))}.",f"Multiply by $({b})^{n}$."],
                     "Scaling affects every row.")
        A=s.Matrix([[1,a],[b,X]])
        return p(k,f"For which real $x$ is {M(A)} singular?",a*b,r"$\det A=0$ for a singular square matrix.",
                 "Solve the determinant equation.","Subtract the off-diagonal product from the diagonal product.",
                 [f"$\\det A={L(A.det())}$.","Set this expression equal to zero."],
                 "An entry can be zero while the matrix is invertible.",used=("determinant",))
    A=unimodular(r,2)*s.diag(a,b)
    B=A*vec(r,2)
    j=r.randrange(2)
    C=A.copy()
    C[:,j]=B
    return p(k,f"Use Cramer’s rule to find $x_{j+1}$ from $Ax=b$ with $A={L(A)},b={L(B)}$.",
             C.det()/A.det(),r"$x_j=\det(A_j)/\det A$.","Replace a column with the right-hand side.",
             f"Replace column {j+1}.",[f"$A_{j+1}={L(C)}$.",f"Divide {C.det()} by {A.det()}."],
             "Use the original determinant in the denominator.",used=("determinant",))


def geometry(k,r):
    a,b,c=[nz(r) for _ in range(3)]
    P=vec(r)
    v=s.Matrix([1,a,b])
    w=s.Matrix([0,1,c])
    u=a*v+w
    n=v.cross(w)
    if k=="interpolate":
        t=s.Rational(r.randint(1,4),5)
        return p(k,f"Find the point {M(t)} of the way from {M(P)} to {M(P+v)}.",P+t*v,
                 "$P+t(Q-P)$.","Find the displacement before scaling.","Compute $Q-P$.",
                 [f"The displacement is {M(v)}.",f"Scale by {M(t)} and add to the starting point."],
                 "Scale the displacement, then add the starting point.",kind="vector")
    if k=="dot":
        d=v.dot(w)
        if r.randrange(2):
            return p(k,f"Find the cosine of the angle between {M(v)} and {M(w)}.",s.simplify(d/(v.norm()*w.norm())),
                     r"$\cos\theta=(v\cdot w)/(\|v\|\|w\|)$.","Compute the dot product and both lengths.",
                     "Multiply corresponding components and sum.",
                     [f"The dot product is {d}.",f"The lengths are {M(v.norm())} and {M(w.norm())}."],
                     "Divide by the product of lengths rather than squared lengths.")
        return p(k,f"Find the distance between {M(P)} and {M(P+u)}.",u.norm(),
                 r"$d(P,Q)=\|Q-P\|$.","Compute the norm of the displacement.","Subtract the point coordinates.",
                 [f"The displacement is {M(u)}.","Take the square root of the sum of squares."],
                 "The dot product of the two points does not measure their distance.")
    if k=="projection":
        proj=(u.dot(v)/v.dot(v))*v
        return p(k,f"Find the projection of $u={L(u)}$ onto $v={L(v)}$.",proj,
                 r"$\operatorname{proj}_v u=(u\cdot v)/(v\cdot v)\,v$.","Find the scalar multiplying v.",
                 "Compute the two dot products.",[f"$u\\cdot v={u.dot(v)}$ and $v\\cdot v={v.dot(v)}$.",
                 f"Multiply v by {M(u.dot(v)/v.dot(v))}."],"The projection lies along v.",kind="vector",used=("dot",))
    if k=="line":
        return p(k,f"Give a point and direction for the line through {M(P)} and {M(P+v)}.",s.Matrix.vstack(P.T,v.T),
                 "$x=P+t(Q-P)$.","Use any point on the line and a nonzero parallel vector.",
                 "Subtract P from Q.",[f"One direction is {M(v)}.",f"Take {M(P)} as a point on the line."],
                 "Directions may be rescaled, but the zero vector is invalid.",kind="line",
                 display=f"$x={L(P)}+t{L(v)}$",used=("interpolate",))
    if k=="plane":
        d=n.dot(P)
        return p(k,f"Find a plane through {M(P)}, {M(P+v)} and {M(P+w)}. Enter coefficients of $ax+by+cz=d$.",
                 s.Matrix([*n,d]),r"$n=(Q-P)\times(R-P)$, $n\cdot x=n\cdot P$.",
                 "Cross two directions lying in the plane.","Form two differences from the first point.",
                 [f"The directions are {M(v)} and {M(w)}.",f"The cross product is {M(n)} and $n\\cdot P={d}$."],
                 "A vector in the plane is not a normal.",kind="plane",display=M(sum(z*j for z,j in zip(n,s.symbols("x y z"))))+f" = {M(d)}",used=("cross",))
    if k=="distance":
        Q=P+u+s.Matrix([0,0,c])
        if r.randrange(2):
            d=s.simplify(abs(n.dot(Q-P))/n.norm())
            return p(k,f"Find the distance from {M(Q)} to the plane with normal {M(n)} through {M(P)}.",d,
                     r"$d=|n\cdot(Q-P)|/\|n\|$.","Project the displacement onto the normal.",
                     "Subtract the known point of the plane from Q.",[f"The normal dot product is {n.dot(Q-P)}.",
                     f"Take its absolute value and divide by {M(n.norm())}."],
                     "Distance is nonnegative.",used=("projection","dot"))
        normal=(Q-P).cross(v)
        return p(k,f"Find the shortest distance from {M(Q)} to the line $x={L(P)}+t{L(v)}$.",s.simplify(normal.norm()/v.norm()),
                 r"$d=\|(Q-P)\times v\|/\|v\|$.","Use the area of a parallelogram divided by base length.",
                 "Form $Q-P$.",[f"The cross product is {M(normal)}.",f"Divide its norm by {M(v.norm())}."],
                 "Use a displacement from a point on the line.",used=("cross","dot"))
    if r.randrange(2):
        return p(k,f"Find the area of the triangle with vertices {M(P)}, {M(P+v)}, {M(P+w)}.",n.norm()/2,
                 r"$\mathrm{Area}=\frac12\|v\times w\|$.","Cross vectors from the same vertex.","Subtract the first vertex from the other two.",
                 [f"The edge cross product is {M(n)}.","Halve its magnitude."],"The parallelogram has twice the triangle's area.")
    q=s.Matrix([0,0,c])
    return p(k,f"Find the volume of the parallelepiped with edges {M(v)}, {M(w)}, {M(q)}.",abs(n.dot(q)),
             r"$V=|(v\times w)\cdot q|$.","Compute the scalar triple product.","Cross the first two edges.",
             [f"The cross product is {M(n)}.",f"Take the absolute value of the dot product {n.dot(q)}."],"The signed triple product can be negative.")


def spaces(k,r):
    a,b,c=[nz(r) for _ in range(3)]
    v=s.Matrix([1,a,0])
    w=s.Matrix([0,1,b])
    V=s.Matrix.hstack(v,w)
    if k=="axioms":
        if r.randrange(2):
            return p(k,f"Define $(x,y)\\oplus(u,v)=(x+u+({a}),y+v+({b}))$ on $\\mathbb R^2$. Find the additive identity.",
                     s.Matrix([-a,-b]),r"$v\oplus 0_V=v$.","Solve the identity equation for an arbitrary vector.",
                     "Call the candidate identity $(h,k)$.",[f"The coordinates require $h+({a})=0$ and $k+({b})=0$."],
                     "The identity depends on the specified addition.",kind="vector")
        return tf(k,f"With ordinary addition and $k\\odot(x,y)=(kx+({a}),ky)$, scalar multiplication satisfies $1\\odot v=v$.",
                  False,"$1\\odot v=v$ is required.",f"At $v=(0,0)$, the left side is $({a},0)$ and the right side is $(0,0)$.",
                  "Test the zero vector.","Use the defined scalar multiplication.")
    if k=="subspace":
        variant=r.randrange(4)
        condition,truth,reason,first=[
            (f"$x+({a})y=0$",True,"The set is the kernel of a linear functional. It contains zero and is closed under vector addition and scalar multiplication.","Apply the defining equation to a linear combination."),
            (f"$x+({a})y={b}$",False,"The zero vector fails the nonhomogeneous equation.","Substitute the zero vector."),
            ("$xy\\ge 0$",False,"The vectors $(2,1,0)$ and $(-1,-2,0)$ both belong, but their sum $(1,-1,0)$ does not.","Look for two members whose sum changes sign in one coordinate."),
            (f"$x+({a})y\\ge0$",False,"The vector $(1,0,0)$ belongs but its negative does not.","Try a negative scalar.")
        ][variant]
        if r.randrange(4)==0:
            return p(k,f"Prove or give a counterexample: the set of vectors in $\\mathbb R^3$ satisfying {condition} is a subspace.",
                     "Subspace" if truth else "Not a subspace","A subspace contains zero and is closed under linear combinations.",
                     "Use the subspace criterion.",first,[reason],"One closure failure suffices for a counterexample.",kind="proof")
        return tf(k,f"The set of vectors in $\\mathbb R^3$ satisfying {condition} is a subspace.",truth,
                  "A subspace contains zero and is closed under linear combinations.",reason,first,
                  "Check both closure conditions; checking only zero is insufficient.")
    if k=="span":
        in_span=r.choice([True,False])
        q=a*v+c*w+s.Matrix([0,0,0 if in_span else b])
        return tf(k,f"The vector {M(q)} lies in the span of {M(v)} and {M(w)}.",in_span,
                  r"$q\in\operatorname{span}\{v,w\}\iff [v\ w]x=q$ is consistent.",
                  f"The first two coordinates force coefficients {a} and {c}. The predicted last coordinate is {b*c}, while the target is {q[-1]}.",
                  "Use the first coordinate to fix the first coefficient.","Verify every coordinate.")
    if k=="independent":
        q=s.Matrix([1,c,X])
        det=V.row_join(q).det()
        value=s.solve(det,X)[0]
        return p(k,f"For which value of $x$ are {M(v)}, {M(w)}, and {M(q)} linearly dependent?",value,
                 r"$\det[v\ w\ q]=0$ for a dependent square column set.","Make a matrix with the three columns.",
                 "Expand along the first row or clear the first column.",[f"The determinant is {M(det)}.","Set it to zero."],
                 "Exactly the singular values produce dependence.",used=("determinant",))
    if k=="basis":
        B=s.Matrix([[-a,-b],[1,0],[0,1]])
        return p(k,f"Give a basis of the coefficient vectors $(c_0,c_1,c_2)$ for polynomials $p(x)=c_0+c_1x+c_2x^2$ with $c_0+({a})c_1+({b})c_2=0$.",
                 B,"Solve for the pivot coefficient in terms of free ones.","Parameterize the homogeneous equation.",
                 "Take $c_1,c_2$ as free variables.",[f"Setting them in turn to 1 and 0 gives {M(B[:,0])} and {M(B[:,1])}.",
                 "These are independent because their last two coordinates are the standard basis."],
                 "A spanning set must also be independent to be a basis.",kind="basis")
    if k=="coordinates":
        B=unimodular(r,3)
        coeff=vec(r)
        q=B*coeff
        polys=[sum(B[i,j]*X**i for i in range(3)) for j in range(3)]
        return p(k,f"Find the coordinates of {M(sum(q[i]*X**i for i in range(3)))} in the ordered basis {', '.join(map(M,polys))} of $P_2$.",
                 coeff,"$B[p]_B=p$ in standard coordinates.","Match coefficients of like powers.",
                 "Write the basis coefficient vectors as columns.",[f"The coefficient matrix is {M(B)}.",
                 f"The right side is {M(q)}. Solving gives {M(coeff)}."],"Keep the stated basis order.",kind="vector",used=("solve",))
    if k=="dimension":
        rank=r.choice([1,2,3])
        candidates=[v, a*v, w if rank>=2 else b*v, s.Matrix([0,0,1]) if rank==3 else c*v]
        r.shuffle(candidates)
        A=s.Matrix.hstack(*candidates)
        return p(k,f"Find the dimension of the span of the columns of {M(A)}.",rank,
                 "Dimension of the column span is the number of pivots.","Row reduce and count pivots.",
                 "Place the vectors in columns.",[f"RREF is {M(A.rref()[0])}.",f"There are {rank} pivots."],
                 "The number of input vectors can exceed the dimension.",used=("rref",))
    if k=="fundamental":
        n=r.choice([3,4])
        C=unimodular(r,n)
        A=s.diag(1,1,*([0]*(n-2)))*C
        A=unimodular(r,n)*A
        name=r.choice(["row","column","null"])
        R,piv=A.rref()
        vectors={"row":A.rowspace(),"column":A.columnspace(),"null":A.nullspace()}[name]
        vectors=[x.T if x.rows==1 else x for x in vectors]
        return p(k,f"Find a basis for the {name} space of {M(A)}.",s.Matrix.hstack(*vectors),
                 "Use RREF for pivot positions and homogeneous solution equations.","Determine which vectors describe the requested space.",
                 "Reduce the matrix to find its pivots.",[f"RREF is {M(R)} and pivots are in columns {', '.join(str(i+1) for i in piv)}.",
                 {"row":"Use nonzero rows of the reduced matrix.","column":"Use pivot columns from the original matrix.",
                  "null":"Solve the homogeneous equations, setting free variables to standard coordinate vectors."}[name]],
                 "For column space, take pivot columns from the original matrix.",kind="basis",used=("rref",),
                 display=", ".join(map(M,vectors)))
    U=s.Matrix.hstack(v,a*v+w)
    Q,R=U.QRdecomposition()
    if k=="gram":
        return p(k,f"Use Gram–Schmidt to find an orthonormal basis for the span of the columns of {M(U)}.",Q,
                 r"$w_2=v_2-\operatorname{proj}_{v_1}v_2$, $q_j=w_j/\|w_j\|$.",
                 "Remove the component parallel to the first vector before normalizing.","Find the dot products for the first projection.",
                 [f"The first orthogonal vector is {M(v)}.",
                  f"Subtract the projection of the second column onto it to get {M(U[:,1]-(U[:,1].dot(v)/v.dot(v))*v)}.",
                  "Normalize both orthogonal vectors."],"Independence by itself does not mean orthogonality.",
                 kind="orthonormal",used=("projection",),display=", ".join(M(Q[:,j]) for j in range(Q.cols)))
    if k=="qr":
        return p(k,f"Find the upper-triangular factor $R$ of the reduced QR factorization with positive diagonal for $A={L(U)}$.",R,
                 r"$A=QR$ with $Q^TQ=I$ and $R=Q^TA$.","Orthonormalize the columns in order.",
                 "Normalize the first column to obtain the first column of Q.",
                 [f"Gram–Schmidt gives $Q={L(Q)}$.",f"Compute $Q^TA={L(R)}$."],
                 "Positive diagonal fixes the column signs.",kind="matrix",used=("gram","projection","matrix"))
    q=vec(r)
    j=r.randrange(2)
    return p(k,f"Find the coefficient of $q_{j+1}$ in $\\operatorname{{proj}}_W u$ for $u={L(q)}$ and the orthonormal basis $q_1={L(Q[:,0])},q_2={L(Q[:,1])}$ of $W$.",
             s.simplify(q.dot(Q[:,j])),r"$\operatorname{proj}_W u=\sum_j(u\cdot q_j)q_j$.",
             "Extract the requested dot product.",f"Use basis vector {j+1}.",
             [f"Multiply corresponding coordinates of $u$ and $q_{j+1}$, then add."],
             "The coefficient formula assumes unit-length orthogonal vectors.",used=("dot",))


def eigen(k,r,level):
    n=2 if level<=3 else 3
    values=r.sample([-2,-1,0,1,2,3],n)
    P=unimodular(r,n)
    D=s.diag(*values)
    decision=k=="diagonal" and r.randrange(3)==0
    deficient=decision and r.randrange(2)==0
    if decision:
        values[1]=values[0]
        D[1,1]=D[0,0]
        if deficient:
            D[0,1]=1
    A=P*D*P.inv()
    lam=s.Symbol("lambda")
    eq=r"$p_A(\lambda)=\det(\lambda I-A)$. Eigenvectors satisfy $(A-\lambda I)v=0$."
    char=A.charpoly(lam).as_expr()
    if k=="eigen":
        return p(k,f"Find the characteristic polynomial $p_A(x)=\\det(xI-A)$ for $A={L(A)}$.",char.subs(lam,X),eq,
                 "Subtract A from the scalar identity and expand its determinant.","Write x on the diagonal of xI.",
                 [f"Compute $\\det(xI-A)$ to obtain {M(char.subs(lam,X))}.",
                  f"It factors as {M(s.factor(char.subs(lam,X)))}."],"Use the stated sign convention.",used=("determinant",))
    if k=="eigenvector":
        value=values[0]
        N=A-value*s.eye(n)
        return p(k,f"Find a nonzero eigenvector of $A={L(A)}$ for $\\lambda={value}$.",P[:,0],eq,
                 "Solve the homogeneous system at the given eigenvalue.","Subtract the eigenvalue from the diagonal.",
                 [f"Solve ${L(N)}v=0$.",f"The reduced coefficient matrix is {M(N.rref()[0])}."],
                 "The zero vector cannot serve as an eigenvector.",kind="eigenvector",context=N,used=("rref",))
    if k=="similar":
        size=r.randint(2,6)
        claim,truth,reason=r.choice([
            ("have the same characteristic polynomial",True,r"$\lambda I-P^{-1}AP=P^{-1}(\lambda I-A)P$, so determinants agree."),
            ("have the same determinant",True,r"$\det(P^{-1}AP)=\det A$ by multiplicativity."),
            ("have the same entries",False,"Conjugating a diagonal matrix with unequal diagonal entries by a swap matrix permutes those entries."),
            ("have the same eigenvectors",False,"Conjugate a diagonal matrix with distinct entries by a shear. The shear changes an eigendirection."),
            ("have the same rank",True,"Left and right multiplication by invertible matrices preserve rank.")])
        return tf(k,f"Similar ${size}\\times{size}$ matrices always {claim}.",truth,r"$B=P^{-1}AP$.",reason,
                  "Conjugate the expression or test a diagonal matrix and a shear.","Similarity preserves eigenvalues. It transports eigenspaces by a change of coordinates.")
    if k=="powers":
        j=r.choice([3,4,5])
        c=vec(r,n)
        ans=P*D**j*c
        return p(k,f"A matrix has eigenvector matrix $P={L(P)}$ with associated diagonal $D={L(D)}$. For $v_0=P{L(c)}$, find $A^{j}v_0$.",
                 ans,r"$A^j=P D^j P^{-1}$.","Raise each eigenvalue to the requested power before reconstructing.",
                 "The coefficients in the eigenbasis are given.",
                 [f"Scale the eigenbasis coefficients to {M(D**j*c)}.",f"Multiply by P to get {M(ans)}."],
                 "Raise each eigenvalue to a power, rather than raising the coefficients.",kind="vector",used=("matrix",))
    if decision:
        mult=values.count(values[0])
        dim=len((A-values[0]*s.eye(n)).nullspace())
        return p(k,f"Is $A={L(A)}$ diagonalizable over the reals?", "No" if deficient else "Yes",eq,
                 "Compare algebraic and geometric multiplicity.","Find repeated roots of the characteristic polynomial.",
                 [f"$p_A(\\lambda)={L(s.factor(char))}$.",f"Eigenvalue {values[0]} has algebraic multiplicity {mult} and eigenspace dimension {dim}.","Every eigenspace has the needed dimension." if not deficient else "That eigenspace is too small."],
                 "Repeated eigenvalues require a dimension check.",kind="text",choices=["Yes","No"],used=("eigen","eigenvector"))
    eig_part=p("eigen","Find the set of eigenvalues.",values,eq,"Factor the characteristic polynomial.","Form the characteristic determinant.",
               [f"The characteristic polynomial factors as {M(s.factor(char))}.","Set each factor to zero."],
               "Include zero if it is a root.",kind="set",used=("determinant",))
    diag=p(k,"Give an invertible matrix $P$ such that $P^{-1}AP$ is diagonal.",P,
           eq+r" Then $A=PDP^{-1}$.", "Choose a basis from the eigenspaces.",
           "Form the kernels for the distinct eigenvalues.",[f"The characteristic polynomial is {M(s.factor(char))}.",
           f"One choice of eigenvector columns is $P={L(P)}$.",f"In that column order, $D={L(D)}$."],
           "Align diagonal entries with the corresponding eigenvector columns. Check by multiplying $AP=PD$.",
           kind="diagonal",context=A,used=("eigenvector","basis"))
    if level>=4:
        return f"Consider $A={L(A)}$.",[eig_part,diag]
    diag.prompt=f"For $A={L(A)}$, "+diag.prompt[0].lower()+diag.prompt[1:]
    diag.used+=("eigen",)
    return diag


def dynamics(k,r,level):
    a,b=r.sample(range(1,9),2)
    h=s.Rational(a,10)
    f=s.Rational(b,10)
    A=s.Matrix([[1-h,f],[h,1-f]])
    if k=="stochastic":
        variant=r.randrange(4)
        B=[A,s.Matrix([[1,f],[0,1-f]]),s.Matrix([[0,1],[1,0]]),s.Matrix([[1+h,f],[-h,1-f]])][variant]
        reason=[
            "All entries are positive and the columns sum to one.",
            "The lower-left entry stays zero in every power. The first state is absorbing.",
            "The powers alternate between the swap and identity, so none are strictly positive.",
            "The lower-left entry is negative, so this matrix is not stochastic."
        ][variant]
        return tf(k,f"The matrix {M(B)} is a regular column-stochastic matrix.",variant==0,
                  "Column-stochastic matrices have nonnegative entries and unit column sums. Regular means some positive integer power is strictly positive.",
                  reason,"Start by checking entries and column sums.","One zero entry need not make a stochastic matrix irregular.")
    j=r.choice([2,3])
    start=r.randrange(2)
    target=r.randrange(2)
    names=["On time","Late"]
    if level>=4 and r.randrange(2):
        c=s.Rational(r.randint(2,7),10)
        A=s.Matrix([[0,f,1-c],[h,0,c],[1-h,1-f,0]])
        names=["Route A","Route B","Route C"]
    q=A.cols
    state=s.eye(q)[:,start]
    finite=p("markov",f"Beginning in {names[start]}, find the probability of {names[target]} after {j} transitions.",(A**j*state)[target],
             r"$v_j=A^jv_0$.","Iterate the transition matrix on a state column.","Choose the unit vector for the starting state.",
             [f"The starting vector is {M(state)}.",f"One step gives {M(A*state)}.",f"After {j} steps the vector is {M(A**j*state)}."],
             "The source state indexes a column.",used=("matrix",))
    fix=(A-s.eye(q)).nullspace()[0]
    fix=fix/sum(fix)
    steady=p("steady","Find the long-run state distribution.",fix,
             r"$Av=v$ and $\sum_i v_i=1$.","Solve the equilibrium equations and normalize.",
             "Move the unknown vector to the left.",
             [f"The homogeneous coefficient matrix is {M(A-s.eye(q))}.",f"A direction in its null space is {M((A-s.eye(q)).nullspace()[0])}.",
              f"Normalize to obtain {M(fix)}."],
             "An eigenvector for eigenvalue 1 needs normalization to be a probability vector.",kind="vector",used=("solve",))
    if k=="markov" and r.randrange(2):
        header=f"In a two-state model, an on-time bus becomes late with probability {M(h)} and a late bus becomes on time with probability {M(f)} each day."
        finite.prompt=f"{header} It is on time today. Find the probability it is late in {j} days."
        matrix_part=p("markov","Build the transition matrix in the order on time, late.",s.Matrix([[1-h,f],[h,1-f]]),
                      "Each column is the distribution of the next state given the current state.","Fill probabilities one start state at a time.",
                      "Use on time as the first source.",["The probability of remaining on time is one minus the probability of becoming late.",
                      "Use the same rule for the late column."],"Keep the same state order in both dimensions.",kind="matrix")
        B=matrix_part.answer.value
        finite.answer=Answer((B**j)[1,0])
        finite.steps=[f"The transition matrix is {M(B)}.",f"The resulting vector is {M((B**j)[:,0])}."]
        finite.used+=("stochastic",)
        return header,[matrix_part,finite] if level>=4 else [finite]
    header = f"States in order are {', '.join(names)}. The transition matrix (columns are source states) is {M(A)}."
    if k=="steady" and level>=4:
        return header,[finite,steady]
    obj=finite if k=="markov" else steady
    obj.prompt=header+" "+obj.prompt
    return obj


def applications(k,r):
    a,b,c=[nz(r) for _ in range(3)]
    z=a+b*s.I
    if k=="complex":
        w=c+s.I
        mode=r.randrange(4)
        if mode==0:
            return p(k,f"Solve $({L(w)})z={L(z)}$.",s.expand_complex(z/w),
                     r"$1/w=\bar w/|w|^2$.","Multiply numerator and denominator by the conjugate.",
                     "Compute the squared modulus of the divisor.",
                     [f"The numerator becomes {M(s.expand(z*s.conjugate(w)))}.",f"The denominator is {c*c+1}."],
                     "The conjugate changes only the sign of the imaginary part.")
        if mode==1:
            return tf(k,f"For $z={L(z)}$, $z-\\bar z=2i\\operatorname{{Re}}z$.",a==b,
                      r"$z-\bar z=2i\,\operatorname{Im}z$.",f"The left side is {M(2*b*s.I)} and the right side is {M(2*a*s.I)}.",
                      "Write down the conjugate.","Real and imaginary components are real scalars.")
        if mode==2:
            return p(k,f"Find the modulus of {M(z)}.",s.sqrt(a*a+b*b),r"$|a+bi|=\sqrt{a^2+b^2}$.",
                     "Use the Euclidean length of its real and imaginary components.","Square each component.",
                     [f"The sum of squared components is {a*a+b*b}.","Take the nonnegative square root."],
                     "Modulus is a nonnegative real number.")
        return p(k,f"Solve $z+i\\bar z+z={L(2*z+s.I*s.conjugate(z))}$.",z,
                 r"$z=x+iy$ and $\bar z=x-iy$.","Equate real and imaginary parts.",
                 "Substitute $x+iy$ for z and $x-iy$ for its conjugate.",
                 [f"For $z=x+iy$ the left side is $(2x+y)+i(x+2y)$.",
                  f"Solve $2x+y={2*a+b}$ and $x+2y={a+2*b}$."],"Conjugate z before multiplying by i.")
    if k=="complexmatrix":
        if r.randrange(2):
            A=s.Matrix([[1,z],[s.I,c+s.I*z]])
            ans=A.inv().applyfunc(s.expand_complex)
            return p(k,f"Find the inverse of {M(A)} over the complex numbers.",ans,
                     r"$A^{-1}=(ad-bc)^{-1}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}$.",
                     "Use the adjugate or complex row operations.","Compute the determinant using $i^2=-1$.",
                     [f"The determinant is {c}.",f"The adjugate is {M(A.adjugate())}.","Divide every entry by the determinant."],
                     "Ordinary inverse formulas still apply to complex entries.",kind="matrix",used=("inverse","complex"))
        A=s.Matrix([[z,1,s.I],[s.I*z,s.I,-1],[c*z,c,c*s.I]])
        R=A.rref()[0].applyfunc(s.expand_complex)
        return p(k,f"Find the RREF over the complex numbers of {M(A)}.",R,
                 "Elementary row operations apply over the complex field.","Normalize the first pivot and clear its column.",
                 "Divide the first row by its leading complex entry.",["Rows 2 and 3 are multiples of row 1.",
                 f"Clear both rows and normalize row 1 to get {M(R)}."],"Complex nonzero entries are valid pivots.",
                 kind="matrix",used=("rref","complex"))
    if k=="polar":
        radius=r.choice([1,2,3])
        angle=s.pi*r.choice([-3,-2,-1,0,1,2,3])/4
        w=s.expand_complex(radius*s.exp(s.I*angle))
        variant=r.randrange(3)
        if variant==0:
            return p(k,f"Find the principal argument of {M(w)} in $(-\\pi,\\pi]$.",angle,
                     r"$z=r(\cos\theta+i\sin\theta)$.","Identify the quadrant first.","Use the signs of the real and imaginary parts.",
                     [f"The modulus is {radius}.",f"The unit direction is {M(w/radius)}. Its principal angle is {M(angle)}."],
                     "An arctangent value alone can select the wrong quadrant.")
        if variant==1:
            j=r.randint(3,12)
            return p(k,f"Express $({L(w)})^{j}$ in any exact complex form.",
                     s.expand_complex(radius**j*s.exp(s.I*angle*j)),
                     r"$(re^{i\theta})^j=r^je^{ij\theta}$.","Convert to polar form, then apply De Moivre’s formula.",
                     "Find the modulus and angle of the base.",[f"The modulus is {radius}; one angle is {M(angle)}.",
                     f"Raise the modulus to {j} and multiply the angle by {j}."],"Multiply the argument by the exponent.")
        j=r.choice([2,3,4])
        vals=[s.exp(s.I*(angle+2*s.pi*h)/j)*radius for h in range(j)]
        return p(k,f"Find all complex roots of $z^{j}={L(s.expand_complex(w*radius**(j-1)))}$.",vals,
                 r"$z_k=r^{1/n}e^{i(\theta+2\pi k)/n}$.","Divide the different coterminal arguments by the degree.",
                 "Find the modulus and one argument of the right-hand side.",[f"Its modulus is {radius**j} and one argument is {M(angle)}.",
                 f"The root modulus is {radius} and the angular spacing is {M(2*s.pi/j)}."],
                 "Include every distinct root.",kind="set")
    if k=="hill":
        K=s.Matrix([[1,a],[b,1+a*b]])
        msg="".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(2))
        vals=s.Matrix([ord(ch)-65 for ch in msg])
        cipher="".join(chr(65+int(x)%26) for x in K*vals)
        decode=r.choice([False,True])
        return p(k,f"{'Decode' if decode else 'Encode'} the Hill cipher block {cipher if decode else msg} using encryption matrix $K={L(K)}$. Use A=0 through Z=25 and column blocks.",
                 msg if decode else cipher,r"$c\equiv Km\pmod{26}$, $m\equiv K^{-1}c\pmod{26}$.",
                 "Convert the letters to a column and compute the needed product.",
                 "Write the two letter indices in the given order.",
                 [f"The matrix determinant is 1, so its inverse is {M(K.inv())} modulo 26.",
                  f"Multiply by {'the inverse' if decode else 'the encryption matrix'}, then reduce entries modulo 26."],
                 "For decryption use a modular inverse.",kind="text",used=("matrix","inverse") if decode else ("matrix",))
    if k=="matlab":
        n=r.randrange(2,8)
        opts=[f"x.^{n}",f"x^{n}",f"x*{n}",f"dot(x,{n})",f"abs(x)^{n}"]
        return p(k,f"In MATLAB, which command raises every entry of vector x to the power {n}?",opts[0],
                 "Elementwise power uses .^.","Choose the elementwise operator.","Look for a dot before the power operator.",
                 ["The operator ^ is matrix power, while .^ raises each entry individually."],
                 "A missing dot changes the meaning of the operation.",kind="text",choices=opts)
    claim,truth,reason=r.choice([
        ("$P^{-1}=P^T$",True,"Left multiply the defining identity by the inverse."),
        ("$\\det P=1$",False,"A reflection is orthogonal with determinant −1."),
        ("$\\|Pv\\|=\\|v\\|$ for every vector v",True,r"$\|Pv\|^2=v^TP^TPv=v^Tv$."),
        ("$P=P^T$",False,"A rotation by a right angle is orthogonal and is not symmetric.")])
    return tf(k,f"For every real orthogonal matrix of size {r.randint(2,6)}, {claim}.",truth,
              r"$P^TP=I$.",reason,"Use the defining product with the transpose.","Orthogonal need not mean symmetric.")


def options_for(part, r):
    """Create assessment choices while rejecting equivalent distractors."""
    ans=part.answer
    if ans.kind=="proof":
        choices=["Subspace","Not a subspace"]
    elif part.options:
        choices=list(dict.fromkeys([ans.shown(),*part.options]))
    elif ans.kind=="text":
        choices=[ans.shown()]
        if ans.value in ("Subspace","Not a subspace"):
            choices=["Subspace","Not a subspace"]
        else:
            choices.extend(chr(65+(ord(ans.value[0])-65+j)%26)+ans.value[1:] for j in (-2,-1,1,2))
    else:
        value=ans.value
        alternatives=[]
        if ans.kind=="scalar":
            alternatives=[-value,value*2,value/2,value+1,value-1,value+2,value-2,value+3]
        elif ans.kind=="set":
            alternatives=[value[:-1],[-v for v in value],list(reversed(value))[1:],
                          [*(value[:-1]),value[-1]+1],[*(value[:-1]),value[-1]-1],
                          [v+2 for v in value],[v+4 for v in value]]
        else:
            value=value.T if ans.kind in ("basis","orthonormal","basis_subset","basis_extension") else value
            alternatives=[-value,value*2,value.T if value.rows==value.cols else value]
            for i in range(min(len(value),5)):
                for offset in (1,-1):
                    alt=value.copy()
                    alt[i]+=offset
                    alternatives.append(alt)
            if ans.kind=="diagonal":
                alternatives.extend(s.zeros(value.rows) for _ in range(1))
        r.shuffle(alternatives)
        choices=[ans.shown()]
        for wrong in alternatives:
            candidate=Answer(wrong,ans.kind,ans.context)
            shown=candidate.shown()
            if shown not in choices and ans.check(candidate.example()) is False:
                choices.append(shown)
            if len(choices)==5:
                break
    r.shuffle(choices)
    return choices


def paired_claims(item,other):
    first=item.prompt.removesuffix(" True or false? Justify your choice.")
    second=other.prompt.removesuffix(" True or false? Justify your choice.")
    choices=["Neither statement","I only","II only","Both statements"]
    mask=(item.answer.value=="True")+2*(other.answer.value=="True")
    return p(item.skill,f"Which statements are true? I. {first} II. {second}",choices[mask],
             item.equations,"Evaluate each statement separately.","Start with statement I.",
             ["I. "+item.steps[0],"II. "+other.steps[0]],item.mistake,kind="text",choices=choices)


def generate(key,seed,level=None,exam=False):
    skill=SKILLS[key]
    level=skill["difficulty"] if level is None else level
    r=Random(seed)
    if seed < 0:
        from assignment_bank import original
        return original(key, -seed, p, r)
    from expanded import EXPANDED, expanded
    if key in EXPANDED:
        intro, parts = expanded(key, r, level, p)
        if exam:
            # Expanded families assess one task per exam question.
            parts = [next((part for part in reversed(parts) if part.skill == key), parts[-1])]
            for item in parts:
                item.options = options_for(item, r)
        return intro, parts
    if key in CONCEPT_SKILLS:
        prompt, correct, distractors, rule, cue, explanation = concept(key, r)
        item = p(key, prompt, correct, rule, cue, "Compare each choice with the definition.",
                 [explanation], "", kind="text", choices=distractors)
        item.options = options_for(item, r)
        return "", [item]
    group=skill["topic"]
    alternate=variation(key,r,level) if r.randrange(3)==0 else None
    if alternate is not None:
        result=alternate
    elif group in ("Systems & matrices","Determinants"):
        result=systems(key,r)
    elif group=="Euclidean geometry":
        result=geometry(key,r)
    elif group=="Vector spaces":
        result=spaces(key,r)
    elif group=="Eigenvalues & dynamics":
        result=dynamics(key,r,level) if key in ("stochastic","markov","steady") else eigen(key,r,level)
    else:
        result=applications(key,r)
    intro,parts=result if isinstance(result,tuple) else ("",[result])
    if exam and len(parts)>1:
        parts=[next((part for part in reversed(parts) if part.skill==key),parts[-1])]
    if exam and set(parts[0].options)=={"True","False"}:
        for _ in range(6):
            _,candidate=generate(key,r.randrange(2**32),level)
            if len(candidate)==1 and set(candidate[0].options)=={"True","False"} and candidate[0].prompt!=parts[0].prompt:
                parts=[paired_claims(parts[0],candidate[0])]
                break
    for item in parts:
        if exam and item.answer.kind=="proof":
            item.answer.kind="text"
            item.prompt=item.prompt.replace("Prove or give a counterexample: the","Classify the")
        if exam or item.options:
            item.options=options_for(item,r)
    return intro,parts




def variation(k,r,level):
    """Alternate assessment archetypes for the same underlying skill."""
    a,b,c=[nz(r) for _ in range(3)]
    if k=="classify":
        A=s.Matrix([[1,a],[b,X]])
        q=vec(r,2)
        rhs=A.subs(X,a*b)*q
        if r.randrange(2):
            rhs[1]+=c
        consistent=rhs[1]==b*rhs[0]
        tag="infinitely many solutions" if consistent else "no solution"
        return p(k,f"For which real $x$ does $Au={L(rhs)}$ have {tag}, where $A={L(A)}$?",a*b,
                 "Look for a zero coefficient row after elimination.","Reduce the second equation using the first.",
                 f"Subtract {b} times row 1 from row 2.",
                 [f"The second coefficient row becomes $(0,{L(X-a*b)})$ with right side {rhs[1]-b*rhs[0]}.",
                  f"Thus $x={a*b}$ is the only value yielding {tag}."],
                 "Check the right side at the singular parameter.",used=("rref",))
    if k=="rref":
        n=r.choice([4,5,6])
        free=r.choice([1,2,3])
        return p(k,f"A consistent system has {n} variables and {free} free variables. How many pivots does its augmented RREF have?",
                 n-free,"Number of coefficient pivots + number of free variables = number of variables.",
                 "Use the number of free columns and consistency.",
                 "The augmented column has no pivot for a consistent system.",
                 [f"There are {n-free} coefficient pivots and zero augmented-column pivots."],
                 "Count variable columns separately from the augmented column.")
    if k=="determinant":
        A=mat(r,3,3)
        i,j=r.randrange(3),r.randrange(3)
        return p(k,f"Evaluate cofactor $C_{{{i+1},{j+1}}}$ for $A={L(A)}$.",A.cofactor(i,j),
                 r"$C_{ij}=(-1)^{i+j}\det M_{ij}$.","Delete the specified row and column.",
                 f"Cross out row {i+1} and column {j+1}.",
                 [f"The minor matrix is {M(A.minor_submatrix(i,j))} with determinant {A.minor(i,j)}.",
                  f"The checkerboard sign is $(-1)^{{{i+1}+{j+1}}}$."],
                 "A cofactor includes a sign; the minor determinant alone does not.")
    if k=="detlaws":
        n=r.choice([2,3,4])
        return p(k,f"Let $A$ be ${n}\\times{n}$ with $\\det A={a}$. Evaluate $\\det(({b})\\operatorname{{adj}} A)$.",
                 b**n*a**(n-1),r"$\operatorname{adj} A=(\det A)A^{-1}$.", "Take determinants of both factors.",
                 "Combine the two scalar multiples before applying the scaling law.",
                 [f"The scalar is $({b})({a})$ before multiplying by $A^{{-1}}$.",
                  f"Scale its determinant by $(({b})({a}))^{n}$ and divide by {a}."],
                 "The adjugate determinant has exponent n−1 on the original determinant.",used=("inverse",))
    if k=="projection":
        scale=a if a!=1 else -1
        claim,true,proof=r.choice([
            (r"$\operatorname{proj}_{cv}u=\operatorname{proj}_v u$",True,r"The two factors of c in the numerator cancel $c^2$ in the denominator."),
            (r"$\operatorname{proj}_v(cu)=\operatorname{proj}_v u$",False,"Take $u=v$. Scaling u scales its projection by c."),
            (r"$u-\operatorname{proj}_{cv}u$ is orthogonal to v",True,"The residual has zero dot product with the direction, whose span is unchanged by nonzero scaling.")
        ])
        return tf(k,f"Let $c={scale}$, and let v be nonzero. For every u, {claim}.",true,
                  r"$\operatorname{proj}_v u=(u\cdot v)v/(v\cdot v)$.",proof,
                  "Substitute the scaled vector into the appropriate slot.","Scaling the input and scaling the direction have different effects.")
    if k=="plane":
        P=vec(r)
        v=s.Matrix([1,a,b])
        n=s.Matrix([-a,1,0])
        tag=r.randrange(3)
        q=v if tag!=1 else v+s.Matrix([0,1,0])
        d=n.dot(P)+(b if tag==2 else 0)
        expr=M(sum(z*j for z,j in zip(n,s.symbols("x y z"))))
        return tf(k,f"The line $x={L(P)}+t{L(q)}$ is contained in the plane {expr} = {M(d)}.",tag==0,
                  r"$n\cdot(P+tq)=n\cdot P+t(n\cdot q)$.",
                  f"Substitution gives the constant term {n.dot(P)} and parameter coefficient {n.dot(q)}. To remain in the plane, these must be {d} and 0.",
                  "Check one point and whether the direction is orthogonal to the normal.","Intersecting once does not establish containment.")
    if k=="subspace":
        n=r.randint(2,20)
        val=0 if r.randrange(2) else b
        return tf(k,f"The polynomials $p\\in P_{n}$ with $p({a})={val}$ form a subspace.",val==0,
                  "Evaluation at a point is a linear functional.",
                  "This is the kernel of evaluation, hence a subspace." if val==0 else "The zero polynomial has value zero, so it is excluded.",
                  "Check the zero polynomial and linear combinations.","A fixed nonzero evaluation gives an affine constraint.")
    if k=="basis":
        Vs=s.Matrix([[1,0],[a,0],[0,1],[0,b]])
        return p(k,f"Give a basis for the space of matrices $\\begin{{pmatrix}}u&{a}u\\\\v&{b}v\\end{{pmatrix}}$. Enter each basis matrix as four row-major entries.",
                 Vs,"Separate independent coefficients of the parameters.","Extract the matrix multiplying each free variable.",
                 "Set one parameter to 1 and the other to 0.",
                 [f"The coefficient matrices are {M(s.Matrix(2,2,list(Vs[:,0])))} and {M(s.Matrix(2,2,list(Vs[:,1])))}.",
                  "Each controls a different row and is nonzero, so they form a basis."],
                 "An independent basis needs one vector for each independent parameter.",kind="basis")
    if k=="dimension":
        n=r.randint(2,8)
        return p(k,f"Find the dimension of the real vector space of ${n}\\times{n}$ skew-symmetric matrices.",n*(n-1)//2,
                 "$A^T=-A$.","Count independent entries instead of all entries.",
                 "The diagonal must be zero.",
                 ["Once the strictly upper-triangular entries are set, the lower-triangular entries are forced.",
                  f"The independent-entry count is ${n}({n}-1)/2$."],
                 "Strictly upper-triangular entries exclude the diagonal.")
    if k=="fundamental":
        m,n=r.sample(range(3,8),2)
        rank=r.randint(1,min(m,n))
        return p(k,f"Let $A$ be ${m}\\times{n}$ of rank {rank}. What is the dimension of its null space?",n-rank,
                 r"$\operatorname{rank} A+\operatorname{nullity}A=n$ for n columns.",
                 "Find the number of free variables.","Use the number of columns, which counts unknowns.",
                 [f"There are {rank} pivot columns out of {n}. The remaining {n-rank} are free."],
                 "Nullity is based on the number of columns, not the number of rows.",used=("dimension",))
    if k=="gram" and level>=3:
        first=s.Matrix([1,1,0])
        second=s.Matrix([1,-1,0])
        third=a*first+b*second+s.Matrix([0,0,c])
        q=s.Matrix([0,0,c])
        return p(k,f"In Gram–Schmidt the first two orthogonal vectors are {M(first)} and {M(second)}. Find the third before normalization if the third input is {M(third)}.",
                 q,r"$w_3=u_3-\operatorname{proj}_{w_1}u_3-\operatorname{proj}_{w_2}u_3$.",
                 "Subtract both projections from the third input.","Compute its dot products with the two earlier vectors.",
                 [f"The projections are {M(a*first)} and {M(b*second)}.",f"The residual is {M(q)}."],
                 "Subtract projections onto both prior orthogonal vectors.",kind="vector",used=("projection",))
    if k=="eigenvector":
        A=s.Matrix([[X,a],[c,b]])
        v=s.Matrix([1,-1])
        value=b-c
        return p(k,f"For what real $x$ is $v={L(v)}$ an eigenvector of $A={L(A)}$?",value+a,
                 "$Av=\\lambda v$ for a nonzero v.","Use the known second row to determine the eigenvalue.",
                 "Multiply the second row by v.",
                 [f"The second entry is {c-b}, giving $\\lambda={value}$.",
                  f"The first entry requires $x-({a})={value}$."],
                 "Both equations must give the same eigenvalue.",used=("matrix",))
    if k=="stochastic":
        f=s.Rational(r.randint(1,8),10)
        B=s.Matrix([[1-f,1],[f,0]])
        return tf(k,f"The matrix {M(B)} is regular column-stochastic.",True,
                  "Some positive integer power must have all entries positive.",
                  f"The columns sum to one and the square is {M(B**2)}, which is strictly positive.",
                  "Check the square before ruling it out.","The original matrix may contain zeros.",)
    if k=="matlab":
        rows,cols=r.sample(range(2,8),2)
        options=[f"zeros({rows},{cols})",f"zeros({cols},{rows})",f"ones({rows},{cols})",
                 f"eye({rows},{cols})",f"zeros({rows})"]
        return p(k,f"Which MATLAB expression creates a zero matrix with {rows} rows and {cols} columns?",options[0],
                 "MATLAB constructors take row count first.","Choose the zero-matrix constructor.",
                 "The first argument is the row count.",
                 [f"Use zeros with arguments {rows} and {cols} in that order."],
                 "A single scalar argument creates a square matrix.",kind="text",choices=options)
    return None
