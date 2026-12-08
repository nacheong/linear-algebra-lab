"""The 61 academic source problems, transcribed into the app's math grammar.

Only mathematical statements are retained. Account information, attempts, marks,
page scripts, scantron exercises, and answer-letter ordering are not imported.
Answers are calculated from the stated data, rather than students' submissions.
"""
import sympy as s

from answers import T, X, math as M, latex as L
from expanded import elimination, gram_schmidt


SOURCE_SKILLS = {
    1: ["rref", "wide_solve", "solve", "solve", "classify", "interpolation_setup",
        "classify", "trace_products", "trace_products", "shape", "interpolation_setup"],
    2: ["matrix_equation", "detlaws", "matrix_equation", "matrix_equation", "identity",
        "inverse_full", "elementary", "elementary", "classify", "invertible", "matrix_structure", "matrix_structure"],
    3: ["det_reduction", "det_reduction", "detlaws", "inverse", "identity", "eigen",
        "eigenvector", "eigenspace_full", "diagonal", "powers"],
    4: ["markov", "steady", "complexmatrix", "polar", "polar", "complex_eigen", "span"],
    5: ["reverse_interpolate", "dot_reasoning", "orth_decompose", "nearest_point", "line", "cross",
        "cross_reasoning", "axioms_full", "closure_reasoning", "closure_reasoning", "span"],
    6: ["dependence_relation", "coordinates", "basis", "projection_full", "gram_full", "basis_extend",
        "basis", "dimension_structure", "fundamental_rect", "fundamental_rect"],
}
CATALOG = {100*a+q: dict(assignment=a, number=q, key=key)
           for a, keys in SOURCE_SKILLS.items() for q, key in enumerate(keys, 1)}


def source(code):
    item = CATALOG[code]
    return f"F26 Assignment {item['assignment']} · Problem {item['number']}"


def original(key, code, p, random):
    record = CATALOG[code]
    if record["key"] != key:
        raise ValueError("Assignment problem does not match its skill.")
    a, q = record["assignment"], record["number"]

    def task(prompt, value, equation, steps, *, kind="scalar", context=None, choices=(), used=(), skill=None):
        return p(skill or key, prompt, value, equation, "Start from the defining equation or criterion.",
                 "Write the mathematical objects in the order stated in the question.", steps,
                 "Check the assumptions and verify the result in the original equation.",
                 kind=kind, context=context, choices=choices, used=used)

    def claims(prompt, truths, explanations):
        choices = ["None", "I only", "II only", "I and II only", "III only", "I and III only", "II and III only", "All three"]
        mask = sum(2**i for i, truth in enumerate(truths) if truth)
        return task(prompt, choices[mask], "Check each assertion separately; an always-true assertion needs a general argument.",
                    [f"{label}. {reason}" for label, reason in zip(["I", "II", "III"], explanations)], kind="text", choices=choices)

    if a == 1:
        if q == 1:
            A=s.Matrix([[1,0,2,1],[3,1,3,4],[2,3,1,3]])
            R, steps=elimination(A)
            parts=[task(f"Find the RREF of {M(A)} by Gauss–Jordan elimination.", R,
                        "Use row swaps, nonzero row scaling, and row replacement.", steps, kind="matrix")]
        elif q == 2:
            aug=s.Matrix([[1,-9,0,0,5,-7],[0,0,1,0,-5,8],[0,0,0,1,3,2],[0,0,0,0,0,0]])
            A=aug[:,:-1]; b=aug[:,-1]; u=s.Symbol("u")
            answer=s.Matrix([-7+9*T-5*u,T,8+5*u,2-3*u,u])
            parts=[task(f"The augmented RREF is {M(aug)}. Solve for all five variables; use t,u as independent free parameters.",
                        answer, "Nonpivot variable columns correspond to independent free parameters.",
                        ["Columns 2 and 5 are free. Put $x_2=t$ and $x_5=u$.",
                         f"Read the pivot equations to obtain {M(answer)}."], kind="affine", context=(A,b), used=("rref",))]
        elif q in (3,4):
            aug=(s.Matrix([[1,-1,2,-2],[1,-2,3,4],[3,-2,4,2]]) if q==3 else
                 s.Matrix([[2,2,-2,-4],[1,4,-3,3],[6,12,-10,-2]]))
            A=aug[:,:-1]; b=aug[:,-1]; ans, params=A.gauss_jordan_solve(b)
            ans=ans.subs({v:T for v in params})
            parts=[task(f"Solve the system with augmented matrix {M(aug)}. Give x,y,z, including any free parameter.", ans,
                        "Row-reduce the augmented matrix, then read the pivot equations.", elimination(aug)[1], kind="affine", context=(A,b), used=("rref",))]
        elif q == 5:
            aug=s.Matrix([[1,-4,-6,6,2],[5,-6,-7,5,5],[-11,2,-3,9,-23]])
            parts=[task(f"Does the system with augmented matrix {M(aug)} have one solution, no solution, or infinitely many solutions?",
                        "No solution", "A pivot in the augmented column means inconsistency.", elimination(aug)[1],
                        kind="text", choices=["One solution","No solution","Infinitely many solutions"], used=("rref",))]
        elif q == 6:
            aug=s.Matrix([[25,-5,1,12],[9,-3,1,-2],[0,0,1,5]])
            parts=[task("A parabola $y=ax^2+bx+c$ passes through (-5,12), (-3,-2), and (0,5). Build the augmented system for a,b,c in that order.", aug,
                        "Each point gives the row $(x^2,x,1\\mid y)$.",
                        ["Substitute each x into the coefficient row, and put its y in the last column.", f"This gives {M(aug)}."], kind="matrix")]
        elif q == 7:
            A=s.Matrix([[1,-2,4],[1,7,1],[2,-3,X]])
            parts=[task(f"For which a does the system $A(x,y,z)^T=(1,-17,0)^T$ have infinitely many solutions, where $A={L(A.subs(X,s.Symbol('a')))}$?",
                        s.Rational(23,3), "A singular coefficient matrix is necessary; consistency must also be checked.",
                        ["Subtract row 1 from row 2 and twice row 1 from row 3.",
                         "Then eliminate the second entry of row 3. The last augmented row becomes $(0,0,a-23/3\\mid 0)$.",
                         "Thus $a=23/3$ makes one free variable without a contradiction."], used=("rref",))]
        elif q == 8:
            parts=[claims("For square matrices, which trace statements always hold? I. $\\operatorname{tr}(A^T)=\\operatorname{tr}A$. II. $\\operatorname{tr}(cA)=c\\operatorname{tr}A$. III. $\\operatorname{tr}(A+B)=\\operatorname{tr}A+\\operatorname{tr}B$.",
                          [True,True,True], ["Transposition leaves diagonal entries unchanged.","Scaling multiplies every diagonal entry by c.","Trace is the sum of diagonal entries, so it is additive."])]
        elif q == 9:
            A=s.Matrix([[1,0,-1,3],[-1,3,1,2]])
            B=s.Matrix([[1,0,5],[1,4,-1],[2,-1,1]])
            C=s.Matrix([[1,0],[-5,-2],[2,2]])
            intro=f"$A={L(A)}, B={L(B)}, C={L(C)}$."
            parts=[task(f"{intro} Find entry (3,1) of $B^TC$.", (B.T*C)[2,0], "Use a row–column dot product.",
                        [f"Column 3 of B dotted with column 1 of C gives {M((B.T*C)[2,0])}."], used=("matrix",)),
                   task("Find $\\operatorname{tr}(2BB^T)$.",2*s.trace(B*B.T), "$\\operatorname{tr}(BB^T)$ is the sum of squared entries of B.",
                        [f"The squared-entry sum is {s.trace(B*B.T)}; double it."], used=("matrix",)),
                   task("Find entry (1,3) of $B(CA)$.",(B*C*A)[0,2], "Associativity permits $(BC)A=B(CA)$.",
                        [f"First compute $CA={L(C*A)}$.", f"Multiply its third column by row 1 of B to obtain {(B*C*A)[0,2]}."], used=("matrix",))]
        elif q == 10:
            parts=[task("A is 3 by 15, B is m by n, and $B^TA^T$ is 17 by 3. Find m.",15,
                        "The inner dimensions of a matrix product must agree.", ["$A^T$ is 15 by 3; $B^T$ is n by m. Thus m=15 and n=17."])]
        else:
            A=s.Matrix([[3,7,-1,6],[-2,9,8,-5],[3,2,4,-4]]); b=s.Matrix([2,-3,2])
            parts=[task("Write the coefficient matrix A for the system $3x_1+7x_2-x_3+6x_4=2$, $-2x_1+9x_2+8x_3-5x_4=-3$, $3x_1+2x_2+4x_3-4x_4=2$, using variable order $x_1,x_2,x_3,x_4$.", A,
                        "$Ax=b$ has one coefficient column per unknown.", ["Keep all four unknowns and the same column order in each equation."], kind="matrix"),
                   task("Give the right-hand-side vector b.", b, "Constants belong in b, not in A.", [f"Reading the constants gives {M(b)}."], kind="vector")]

    elif a == 2:
        if q == 1:
            B=s.Matrix([[-1,3],[2,4]]); ans=B.inv().T-4*s.eye(2)
            parts=[task(f"Solve $(A^T+4I)^{{-1}}={L(B)}$ for A.",ans,
                        "Invert, isolate $A^T$, then transpose.",[f"$A^T=B^{{-1}}-4I$.", f"Transpose to obtain {M(ans)}."],kind="matrix",used=("inverse",))]
        elif q == 2:
            A=s.Matrix([[X+1,3*X+3],[3,X+6]])
            parts=[task(f"Find all a for which {M(A.subs(X,s.Symbol('a')))} is not invertible.",[-1,3],"A square matrix is singular exactly when its determinant is zero.",
                        ["The determinant factors as $(a+1)(a-3)$.", "Set each factor to zero."],kind="set",used=("determinant",))]
        elif q == 3:
            parts=[task("For square B,C, solve $(3A^T+5BC)^T=5A-4C$ for A.",r"$A=(5C^TB^T+4C)/2$",
                        "Transposition reverses the order of a product.", ["Expand to $3A+5C^TB^T=5A-4C$.", "Collect A and divide by 2."],kind="text",
                        choices=[r"$A=(5C^TB^T+4C)/2$",r"$A=(5B^TC^T+4C)/2$",r"$A=(5C^TB^T-4C)/2$",r"$A=(5BC^T+4B)/2$"])]
        elif q == 4:
            parts=[task("Invertible square matrices satisfy $(5B^{-1}A^{-1}D)^{-1}=C$. Find A in terms of B,C,D.",r"$A=5DCB^{-1}$",
                        "Reverse factor order when inverting a product.", ["The equation becomes $D^{-1}AB/5=C$.", "Multiply on the left by D and on the right by $B^{-1}$."],kind="text",
                        choices=[r"$A=5DCB^{-1}$",r"$A=5B^{-1}CD$",r"$A=DCB^{-1}/5$",r"$A=5BCD$"])]
        elif q == 5:
            parts=[task("If $A^7-2A-7I=0$, which expression equals $A^{-1}$?",r"$(A^6-2I)/7$",
                        "Factor out A and identify a product equal to I.", ["$A(A^6-2I)=7I$.", "Divide by 7 to construct the inverse."],kind="text",
                        choices=[r"$(A^6-2I)/7$",r"$(2I-A^6)/7$",r"$(A^7-2I)/7$",r"$(A^6+7I)/2$"])]
        elif q == 6:
            A=s.Matrix([[1,1,-2],[10,-1,4],[0,-1,2]])
            parts=[task(f"Find the third row of $A^{{-1}}$ for $A={L(A)}$. Enter its three entries in order.",A.inv().row(2).T,
                        "$[A\\mid I]\\to[I\\mid A^{-1}]$.",elimination(A.row_join(s.eye(3)))[1],kind="vector",used=("rref",))]
        elif q == 7:
            E1=s.diag(1,s.Rational(1,6)); E2=s.Matrix([[1,2],[0,1]])
            A=(E2*E1).inv()
            parts=[task(f"If $E_1={L(E1)}, E_2={L(E2)}$ and $E_2E_1A=I$, find A.", A,
                        "$A=(E_2E_1)^{-1}=E_1^{-1}E_2^{-1}$.",[f"The product is {M(E2*E1)}.",f"Its inverse is {M(A)}."],kind="matrix",used=("inverse",))]
        elif q == 8:
            A=s.Matrix([[1,-2],[-5,7]]); B=s.Matrix([[1,-2],[0,-3]])
            parts=[task(f"Find the elementary matrix E such that $EA=B$ for $A={L(A)}$ and $B={L(B)}$.", B*A.inv(),
                        "Apply the required row operation to the identity.",["Row 2 becomes row 2 plus five times row 1.","Apply that same operation to the 2 by 2 identity."],kind="matrix")]
        elif q == 9:
            parts=[task("Choose b so the system $x_1-2x_2-6x_3=6$, $3x_1-4x_2-7x_3=-8$, $-5x_1+4x_2-3x_3=b$ is consistent.",48,
                        "Every dependence among coefficient rows must also hold among right-hand sides.",["The third coefficient row equals four times row 1 minus three times row 2.","Thus $b=4(6)-3(-8)=48$."],used=("rref",))]
        elif q == 10:
            parts=[claims("For square A,B,C, which statements always hold? I. $(AB)^2=A^2B^2$. II. If $Ax=0$ has infinitely many solutions, A is not invertible. III. $AB=AC$ implies $B=C$.",
                          [False,True,False], ["The middle factors cannot generally be commuted. Noncommuting matrices give counterexamples.","A nontrivial null space prevents invertibility.","Take A=0 and any distinct B,C; cancellation requires invertibility."])]
        elif q == 11:
            u,v,w,d=s.symbols("a b c d")
            S=s.Matrix([[-3,4*u-w,4*u+2*v],[u,2,12],[u+6*v,w,u]])
            K=s.Matrix([[d,4*u-w,4*u+2*v],[u,0,12-5*d],[u+6*v,w,0]])
            parts=[task(f"Find a,b,c making {M(S)} symmetric.",s.Matrix([4,3,12]), "$S=S^T$.",
                        ["Equate the three off-diagonal pairs: $4a-c=a$, $4a+2b=a+6b$, and $c=12$.","Solve to get a=4,b=3,c=12."],kind="vector"),
                   task(f"Find a,b,c,d making {M(K)} skew-symmetric.",s.Matrix([s.Rational(-12,5),s.Rational(3,2),-12,0]),"$K+K^T=0$.",
                        ["The diagonal gives d=0; entry pair (2,3) gives c=-12.","The remaining pairs give 5a=c and 5a+8b=0."],kind="vector")]
        else:
            parts=[task("For which a do $A=\\begin{pmatrix}-6a&2\\\\-5&0\\end{pmatrix}$ and $B=\\begin{pmatrix}1&2\\\\-5&-2\\end{pmatrix}$ commute?",s.Rational(-1,2),
                        "$AB=BA$.",["Compare entry (1,2): $-12a-4=2$.","This gives a=-1/2; the other entries agree at that value."],used=("matrix",))]

    elif a == 3:
        if q == 1:
            A=s.Matrix([[X,1,0],[2,X,2],[2,-8,2]]); poly=s.Poly(A.det(),X)
            parts=[task(f"Find a,b,c such that $\\det {L(A)}=ax^2+bx+c$.",s.Matrix(poly.all_coeffs()),
                        "Expand the determinant and collect powers of x.",[f"The determinant is {M(s.expand(A.det()))}.","Read the coefficients in descending-power order."],kind="vector",used=("determinant",))]
        elif q == 2:
            A=s.Matrix([[-1,0,2,0],[2,2,0,-3],[1,0,-1,-1],[1,0,-1,0]])
            B=s.Matrix([[1,3,0,0,0],[-2,3,0,0,0],[3,-2,-2,0,0],[3,1,3,3,0],[-1,3,3,2,-2]])
            parts=[task(f"Find the determinant of {M(A)}.",A.det(),"Expand along a sparse column.",
                        ["Column 2 has only one nonzero entry. Expand there, then evaluate the remaining 3 by 3 determinant.",f"The result is {A.det()}."],used=("determinant",)),
                   task(f"Find the determinant of {M(B)}.",B.det(),"Eliminate an entry, then use the block-triangular structure.",
                        ["Add twice row 1 to row 2; the second diagonal pivot becomes 9.","The diagonal pivots are 1,9,-2,3,-2; their product is 108."],used=("determinant",))]
        elif q == 3:
            parts=[task("Let $\\det A=-2$, $\\det B=7$ for 3 by 3 matrices. The rows of C are $(a+4g,-g,-6d)$, $(b+4h,-h,-6e)$, $(c+4i,-i,-6f)$, where A has rows (a,b,c),(d,e,f),(g,h,i). Find det C.",12,
                        "Transpose preserves determinant. Track the row operations before transposing.",
                        ["Before transposition, add four times row 3 to row 1, swap rows 2 and 3, and scale the new rows 2 and 3 by -1 and -6.","The net factor is -6, so det C=(-6)(-2)=12."]),
                   task("Find $\\det(6A^{-1}B^T)$.",-756,"$\\det(cM)=c^n\\det M$ and determinants multiply.",["Compute $6^3(1/-2)(7)=-756$."]),
                   task("Find $\\det(-BA^2)$.",-28,"The scalar -1 scales all three rows.",["Compute $(-1)^3(7)(-2)^2=-28$."]),
                   task("Find $\\det(\\operatorname{adj}B)$.",49,"$\\det(\\operatorname{adj}B)=(\\det B)^{n-1}$.",["Here n=3, so the determinant is $7^2=49$."])]
        elif q == 4:
            A=s.Matrix([[3,-1,-3],[2,5,-3],[-2,4,1]])
            parts=[task(f"Find the third row of $\\operatorname{{adj}}A$ for $A={L(A)}$.",A.adjugate().row(2).T,
                        "The adjugate is the TRANSPOSE of the cofactor matrix.",
                        ["Use cofactors C13,C23,C33, not C31,C32,C33.",f"These are {M(A.adjugate().row(2).T)}."],kind="vector",used=("determinant",))]
        elif q == 5:
            parts=[claims("For square matrices, which assertions always hold? I. $\\det A=\\det B$ implies $\\det(A-B)=0$. II. Symmetric A,B have symmetric AB. III. Skew-symmetric A,B have skew-symmetric $A^T+B$.",
                          [False,False,True], ["Take A=I2 and B=-I2. Both determinants are 1, but det(A-B)=4.","Transposing AB gives BA; symmetry requires these products to agree.","The transpose is A-B, which equals the negative of A^T+B because A^T=-A."])]
        elif q == 6:
            A=s.Matrix([[4,4,4],[0,-1,0],[2,5,2]])
            parts=[task(f"Find all eigenvalues of {M(A)}.",list(A.eigenvals()),"Eigenvalues are roots of the characteristic polynomial.",
                        [f"The characteristic polynomial is {M(s.factor(A.charpoly(X).as_expr()))}.","Its roots are -1,0,6."],kind="set",used=("determinant",))]
        elif q == 7:
            parts=[task("The first row of A is (5,-10,5). Given that $(2,-8,-4)^T$ is an eigenvector, find its eigenvalue without knowing the other rows.",35,
                        "Use a known coordinate of $Av=\\lambda v$ where the corresponding v entry is nonzero.",
                        ["The first product entry is $5(2)-10(-8)+5(-4)=70$.","Therefore $2\\lambda=70$ and $\\lambda=35$."],used=("matrix",))]
        elif q in (8,9):
            A=s.Matrix([[1,0,0],[1,0,0],[1,0,0]])
            if q==8:
                B=s.Matrix.hstack(*A.nullspace())
                parts=[task(f"Find a basis for the eigenspace of {M(A)} for eigenvalue zero.",B,"$E_0=\\ker A$.",
                            ["The only equation is x1=0. Coordinates x2,x3 are independent free variables.",f"A basis is {M(B)}."],kind="basis",used=("eigenvector",))]
            else:
                P=s.Matrix([[1,0,0],[1,1,0],[1,0,1]])
                parts=[task(f"Find an invertible P that diagonalizes $A={L(A)}$.",P,"Use a full basis of eigenvectors as the columns of P.",
                            ["Eigenvalue 1 has eigenvector (1,1,1); eigenvalue 0 has eigenspace spanned by e2,e3.",f"Take $P={L(P)}$, giving $P^{{-1}}AP=\\operatorname{{diag}}(1,0,0)$."],kind="diagonal",context=A,used=("eigenspace_full",))]
        else:
            P=s.Matrix([[5,9],[2,-1]]); ans=P*s.diag(4,1)*P.inv()
            parts=[task("A has eigenvalues 2,-1 with respective eigenvectors (5,2),(9,-1). Find $A^2$.",ans,
                        "$A^2=PD^2P^{-1}$.",[f"Take $P={L(P)}$ and $D^2=\\operatorname{{diag}}(4,1)$.",f"Multiplying gives {M(ans)}."],kind="matrix",used=("diagonal",))]

    elif a == 4:
        if q == 1:
            parts=[task("A three-state particle always changes state. From state 1 it is nine times more likely to go to state 2 than state 3. From state 2 it is twice as likely to go to state 3 as state 1. From state 3 it is equally likely to go to states 1 and 2. Find the last row of the column-stochastic transition matrix.",
                        s.Matrix([s.Rational(1,10),s.Rational(2,3),0]),"Each source-state column sums to one.",
                        ["From state 1, split probability as 9/10 and 1/10. From state 2, split it as 1/3 and 2/3.","No particle remains in state 3, so the last entry is zero."],kind="vector",used=("stochastic",))]
        elif q == 2:
            P=s.Matrix([[s.Rational(1,20),s.Rational(1,10)],[s.Rational(19,20),s.Rational(9,10)]])
            parts=[task("A person with flu this year has a 95% chance of no flu next year. A person without flu has a 10% chance of flu next year. Starting with flu, find the probability of flu two years later.",
                        (P**2)[0,0],"Use states (flu,no flu), source columns, and $v_2=P^2v_0$.",
                        [f"The transition matrix is {M(P)}.","The two paths give $(1/20)^2+(19/20)(1/10)=39/400$."],skill="markov"),
                   task("In the long run, what proportion of years has flu?",s.Rational(2,21),"Solve $Pp=p$ with entries summing to one.",
                        ["The balance equation is $(19/20)p=(1/10)(1-p)$.","Thus p=2/21."],used=("solve",))]
        elif q == 3:
            A=s.Matrix([[1+2*s.I,3*s.I],[1+2*s.I,1-2*s.I]])
            z=(-4+3*s.I)**3; w=(5-5*s.I)/(s.I*(5-4*s.I))
            parts=[task("Express $(-4+3i)^3$ as one exact complex number.",s.expand(z),"Expand using $i^2=-1$.",
                        [f"Expansion gives {M(s.expand(z))}."],skill="complex"),
                   task("Express $(5-5i)/(i(5-4i))$ as one exact complex number.",s.expand_complex(w),"Multiply numerator and denominator by the denominator's conjugate.",
                        [f"Simplification gives {M(s.expand_complex(w))}."],skill="complex"),
                   task(f"Find entry (1,1) of the inverse of {M(A)}.",s.expand_complex(A.inv()[0,0]),"For a 2 by 2 matrix, the (1,1) inverse entry is d/det A.",
                        [f"The determinant is {M(s.expand(A.det()))}.",f"Division gives {M(s.expand_complex(A.inv()[0,0]))}."],used=("inverse",))]
        elif q == 4:
            angles=[s.Rational(23,18),s.Rational(13,18),s.Rational(7,9),s.Rational(19,18),s.Rational(8,9),s.Rational(11,9),s.Rational(10,9),s.Rational(17,18)]
            values=[M(s.root(2,3)*(s.cos(t*s.pi)+s.I*s.sin(t*s.pi))) for t in angles]
            parts=[task("Which listed number solves $z^3=-\\sqrt3+i$?",values[-1],"The right-hand side has modulus 2 and argument $5\\pi/6$.",
                        ["The root angles are $5\\pi/18,17\\pi/18,29\\pi/18$ and the modulus is $2^{1/3}$.","Only the option with angle $17\\pi/18$ appears."],kind="text",choices=values)]
        elif q == 5:
            ans=s.Rational(1,2)+s.sqrt(3)/2*s.I
            parts=[task(r"Express $(1/2-\sqrt3\,i/2)^{41}$ as one exact complex number.",ans,"Use De Moivre's theorem.",
                        ["The base has modulus 1 and argument $-\\pi/3$.","The resulting angle $-41\\pi/3$ is equivalent to $\\pi/3$. The answer is $1/2+i\\sqrt3/2$."])]
        elif q == 6:
            A=s.Matrix([[1,0,s.Rational(9,20),0],[0,1,0,s.Rational(9,20)],[-9,s.Rational(9,2),1,0],[s.Rational(9,2),-9,0,1]])
            v=s.Matrix([-s.I,s.I,s.sqrt(30),-s.sqrt(30)])
            value=1+9*s.sqrt(30)/20*s.I
            parts=[task(f"For the dynamical matrix $A={L(A)}$ and eigenvector $v={L(v)}$, find the associated eigenvalue as one complex number.",value,
                        "$Av=\\lambda v$.",["Use the first coordinate and divide by -i.",f"This gives {M(value)}; substitution verifies the other coordinates."],used=("complex", "matrix"))]
        else:
            A=s.Matrix([[-6,2,-2],[-10,5,0],[2,0,0]]); b=s.Matrix([-2,10,-10]); ans=A.inv()*b
            parts=[task("Find c1,c2,c3 such that $c_1(-6,-10,2)+c_2(2,5,0)+c_3(-2,0,0)=(-2,10,-10)$.",ans,
                        "Put the source vectors in columns and solve for the coefficient vector.",elimination(A.row_join(b))[1],kind="vector",used=("solve",))]

    elif a == 5:
        if q == 1:
            P=s.Matrix([2,-5,1]); R=s.Matrix([-1,2,5]); Q=P+4*(R-P)
            parts=[task("P=(2,-5,1) and R=(-1,2,5). R is one quarter of the way from P to Q. Find Q.",Q,
                        "$R=P+(Q-P)/4$.",["Multiply the displacement R-P by 4 and add P.",f"This gives {M(Q)}."],kind="vector",used=("interpolate",))]
        elif q == 2:
            parts=[claims("Which statements always hold? I. If $\\|u\\|=4,\\|v\\|=5,\\|u+v\\|=7$, then $u\\cdot v=4$. II. If $\\|u\\|=2,\\|v\\|=3$, then $|u\\cdot v|\\leq6$. III. $(v\\cdot w)+u$ is a defined vector expression.",
                          [True,True,False],["The squared-norm identity gives (49-16-25)/2=4.","Cauchy–Schwarz gives the bound 2 times 3.","A dot product is a scalar; adding it to a vector is not defined under these operations."])]
        elif q == 3:
            u=s.Matrix([2,-2,1]); v=s.Matrix([-2,2,-3]); residual=u-u.dot(v)/v.dot(v)*v
            parts=[task("Find the component of u=(2,-2,1) orthogonal to a=(-2,2,-3).",residual,
                        "$r=u-\\operatorname{proj}_a u$.",[f"The dot product is {u.dot(v)} and squared norm is {v.dot(v)}.",f"Subtract the projection to obtain {M(residual)}. Its dot product with a is zero."],kind="vector",used=("projection",))]
        elif q == 4:
            parts=[task("Find the point on $-3x+3y+1=0$ closest to (2,3).",s.Matrix([s.Rational(8,3),s.Rational(7,3)]),
                        "The shortest displacement is parallel to the line's normal (-3,3).",["Subtract $((-3)(2)+3(3)+1)/18$ times the normal from (2,3).","The result is (8/3,7/3); substituting into the line gives zero."],kind="vector",used=("projection",))]
        elif q == 5:
            P=s.Matrix([-2,-4,5]); direction=s.Matrix([4,8,3])
            parts=[task("Give a point and direction for the line through (-2,-4,5) and (2,4,8). Enter point; direction.",s.Matrix.vstack(P.T,direction.T),
                        "$x=P+t(Q-P)$.",["Subtract the first point from the second to get (4,8,3).","Use either point and any nonzero rescaling of that direction."],kind="line")]
        elif q == 6:
            u=s.Matrix([-1,10,0]); v=s.Matrix([-1,9,1]); value=u.cross(v).norm()/2
            parts=[task("Find the area of the triangle with vertices (-2,-5,2), (-3,5,2), (-3,4,3).",value,
                        "Triangle area is half the norm of the cross product of two edges from one vertex.",[f"The edges are {M(u)} and {M(v)}.",f"Their cross product is {M(u.cross(v))}; halve its norm to get {M(value)}."])]
        elif q == 7:
            parts=[claims("Which statements always hold in R3? I. $u\\cdot(v\\times w)=4$ implies $w\\cdot(u\\times v)=-4$. II. $(2u+v)\\times(u-2v)=-5(u\\times v)$. III. If u is orthogonal to v,w, it is orthogonal to $\\|w\\|v+\\|v\\|u$.",
                          [False,True,False],["Cyclic permutation preserves the scalar triple product, so it remains +4.","Expand bilinearly: -4(u cross v)+(v cross u)=-5(u cross v).","Take u=e1 and v=w=e2. The displayed vector is e2+e1 and has dot product 1 with u."])]
        elif q == 8:
            parts=[task("On V={(x,y): y>0}, define $(x,y)\\oplus(z,w)=(x+z+2,7yw)$ and ordinary scalar multiplication. Compute (8,2) plus (-2,4) using this addition.",s.Matrix([8,56]),
                        "Use the newly defined operations.",["The first coordinate is 8-2+2; the second is 7 times 2 times 4."],kind="vector"),
                   task("Find the additive identity for this addition.",s.Matrix([-2,s.Rational(1,7)]),"Solve $u\\oplus e=u$.",["The coordinate equations give e1=-2 and e2=1/7."],kind="vector"),
                   task("Find the additive inverse of (-8,7) for this addition.",s.Matrix([4,s.Rational(1,343)]),"The sum must equal the new identity, not (0,0).",["Solve -8+w1+2=-2 and 49 w2=1/7.","The inverse is (4,1/343)."],kind="vector")]
        elif q == 9:
            parts=[claims("Which sets are closed under all real scalar multiples? I. $(a,b)$ with $a+6b=0$. II. 3 by 3 real matrices with trace zero. III. Polynomials with $c_0c_1c_2\\leq0$.",
                          [True,True,False],["A homogeneous linear condition stays zero under scaling.","Trace of kA is k times trace A.","Scale coefficient triple (1,1,-1) by -1; the product becomes positive."])]
        elif q == 10:
            parts=[claims("Which sets are closed under addition? I. $(a,b)$ with $b=a^2$. II. Real 2 by 2 matrices having (2,2) as an eigenvector. III. Polynomials with $c_0=c_2$.",
                          [False,True,True],["(1,1)+(1,1)=(2,2) fails b=a squared.","If Av=alpha v and Bv=beta v, then (A+B)v=(alpha+beta)v. Zero eigenvalues are allowed.","The equality of constant and quadratic coefficients is preserved by sums."])]
        else:
            U=s.Matrix([[2,-2],[-2,2],[1,0]])
            parts=[claims("For $v_1=(2,-2,1)$ and $v_2=(-2,2,0)$, which vectors lie in their span? I. (0,0,2). II. (-2,2,1). III. (-2,2,3).",
                          [True,True,True],["Use coefficients 2,2.","Use coefficients 1,2.","Use coefficients 3,4."])]

    else:
        if q == 1:
            parts=[claims("Which sets are independent? I. (2,-2,1),(-2,2,0),(0,0,2). II. (2,-2,1),(-2,2,0),(-2,2,1). III. (2,-2,1),(-2,2,0),(-2,2,3).",
                          [False,False,False],["The third vector equals twice the first plus twice the second.","The third equals the first plus twice the second.","The third equals three times the first plus four times the second."])]
        elif q == 2:
            parts=[task("Find the coordinates of $4x^2+5x+7$ in the ordered basis $1,1+x,1+x+x^2$ of P2.",s.Matrix([2,1,4]),
                        "Match coefficients in $c_1+c_2(1+x)+c_3(1+x+x^2)=p$.",["The quadratic coefficient gives c3=4; the linear coefficient gives c2=1; the constant gives c1=2."],kind="vector",used=("solve",))]
        elif q == 3:
            parts=[claims("Which sets form a basis for P2? I. $1+4x+7x^2,5+x$. II. $1+x,4x+x^2,1+5x+x^2$. III. $1,1-4x,x,x^2$.",
                          [False,False,False],["Two vectors cannot span a three-dimensional space.","The third polynomial is the sum of the first two, so the set is dependent.","Four vectors in a three-dimensional space must be dependent."])]
        elif q == 4:
            U=s.Matrix([[-8,0],[1,1],[0,-8],[-1,1]]); b=s.Matrix([1,7,-1,-6]); value=U*(U.T*U).inv()*U.T*b
            parts=[task("W is spanned by (-8,1,0,-1) and (0,1,-8,1). Find the projection of (1,7,-1,-6) onto W.",value,
                        "For orthogonal spanning directions, sum $(b\\cdot u_i)u_i/(u_i\\cdot u_i)$.",
                        ["The spanning vectors are orthogonal and each has squared norm 66.","Their dot products with b are 5 and 9.",f"Thus the projection is {M(value)}."],kind="vector",used=("projection",))]
        elif q == 5:
            U=s.Matrix([[-1,0,0],[0,-1,0],[1,1,1],[0,0,-1]]); Q,steps=gram_schmidt(U)
            parts=[task(f"Apply Gram–Schmidt to the columns of {M(U)} to obtain an orthonormal basis of their span in R4.",Q,
                        "Subtract all earlier orthogonal projections, then normalize each nonzero residual.",steps,kind="orthonormal",used=("projection", "gram"))]
        elif q == 6:
            parts=[claims("Which polynomials can be added to $S=\\{1+3x,1-6x^2\\}$ to form a basis for P2? I. $2+3x-7x^2$. II. $4+3x-18x^2$. III. $8+18x-12x^2$.",
                          [True,False,False],["Matching the linear and quadratic coefficients forces coefficients 1 and 7/6, whose constant sum is not 2. Thus this polynomial is outside the span.","It equals the first polynomial plus three times the second.","It equals six times the first plus twice the second."])]
        elif q == 7:
            B=s.Matrix([[1,0],[0,1],[1,4],[1,-3]])
            parts=[task("Find a basis for the subspace of R4 consisting of (a,b,c,d) where c=a+4b and d=a-3b.",B,
                        "Separate the independent parameters a,b.",["Write $(a,b,a+4b,a-3b)=a(1,0,1,1)+b(0,1,4,-3)$.","These two coefficient vectors are independent by their first two coordinates."],kind="basis")]
        elif q == 8:
            parts=[task("Find the dimension of the subspace of 11 by 11 real matrices with every diagonal entry zero.",110,
                        "Count the free entries.",["There are 121 entries; 11 diagonal entries are fixed to zero. The other 110 vary independently."],used=("dimension",))]
        elif q == 9:
            A=s.Matrix([[1,0,1,1],[4,4,7,1],[1,0,1,1]])
            C=s.Matrix.hstack(*A.columnspace()); N=s.Matrix.hstack(*A.nullspace())
            parts=[task(f"Find a basis for the column space of {M(A)}.",C,"Select pivot columns of the original matrix.",
                        [f"RREF is {M(A.rref()[0])}; pivot columns are 1 and 2.",f"Use the original columns {M(C)}."],kind="basis",used=("rref",)),
                   task("Find a basis for its null space.",N,"Solve Ax=0 using an independent parameter for each free column.",
                        ["Columns 3 and 4 are free. Set each free variable to 1 in turn with the other zero.",f"This yields {M(N)}."],kind="basis",used=("rref",))]
        else:
            A=s.Matrix([[1,1,2,-2],[3,-3,-6,4],[7,-5,-9,6],[5,-1,-2,0]])
            parts=[task(f"Find the dimension of the row space of {M(A)}.",A.rank(),"The rank is the number of nonzero echelon rows.",elimination(A)[1]+["There are three pivots."],used=("rref",)),
                   task("Find the dimension of the null space of the same matrix.",A.cols-A.rank(),"Rank plus nullity equals the number of columns.",["There are four columns and three pivots, so nullity is 1."],used=("dimension",))]

    # Every original problem is fixed; only the ordering of supplied choices varies.
    for part in parts:
        if part.options:
            part.options = list(dict.fromkeys([part.answer.shown(), *part.options]))
            random.shuffle(part.options)
    return source(code) + " · Assignment Practice", parts
