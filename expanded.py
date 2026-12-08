"""Assignment-informed generators that assess complete tasks and explain their steps.

Existing seeded templates are left intact so saved reviews remain reproducible.
"""
import sympy as s

from answers import T, X, latex as L, math as M


EXPANDED = frozenset({
    "wide_solve", "inverse_full", "interpolation_setup", "trace_products",
    "matrix_equation", "matrix_structure", "det_reduction", "eigenspace_full",
    "complex_eigen", "reverse_interpolate", "dot_reasoning", "cross_reasoning",
    "orth_decompose", "nearest_point", "axioms_full", "closure_reasoning",
    "dependence_relation", "basis_extend", "basis_extract", "coordinates_reverse",
    "dimension_structure", "fundamental_rect", "gram_full", "projection_full",
})


def nonzero(r):
    return r.choice([-3, -2, -1, 1, 2, 3])


def invertible(r, n):
    """A modest integer matrix with an integer inverse, without rejection sampling."""
    A = s.eye(n)
    for _ in range(n + 1):
        i, j = r.sample(range(n), 2)
        A[i, :] += nonzero(r) * A[j, :]
    return A


def rank_matrix(r, m, n, rank):
    D = s.zeros(m, n)
    for i in range(rank):
        D[i, i] = 1
    return invertible(r, m) * D * invertible(r, n)


def elimination(A):
    """Return RREF and a reproducible row-operation trace, including intermediate matrices."""
    R = A.copy()
    steps = []
    row = 0
    for col in range(R.cols):
        pivot = next((i for i in range(row, R.rows) if R[i, col] != 0), None)
        if pivot is None:
            continue
        if pivot != row:
            R.row_swap(pivot, row)
            steps.append(f"Swap $R_{row+1}$ and $R_{pivot+1}$: {M(R)}.")
        divisor = R[row, col]
        if divisor != 1:
            R[row, :] /= divisor
            steps.append(f"Divide $R_{row+1}$ by {M(divisor)}: {M(R)}.")
        for i in range(R.rows):
            multiple = R[i, col]
            if i != row and multiple != 0:
                R[i, :] -= multiple * R[row, :]
                steps.append(f"$R_{i+1} \\leftarrow R_{i+1}-({L(multiple)})R_{row+1}$: {M(R)}.")
        row += 1
        if row == R.rows:
            break
    return R, steps or ["The matrix is already in reduced row echelon form."]


def gram_schmidt(U):
    orthogonal, normalized, steps = [], [], []
    for j in range(U.cols):
        w = U[:, j]
        terms = []
        for v in orthogonal:
            coefficient = s.cancel(U[:, j].dot(v) / v.dot(v))
            terms.append(M(coefficient * v))
            w -= coefficient * v
        w = w.applyfunc(s.simplify)
        steps.append(f"For input {j+1}, subtract {' and '.join(terms) if terms else 'no earlier projections'} to get $w_{j+1}={L(w)}$.")
        q = (w / s.sqrt(w.dot(w))).applyfunc(s.simplify)
        steps.append(f"Its norm is {M(s.sqrt(w.dot(w)))}; normalize to $q_{j+1}={L(q)}$.")
        orthogonal.append(w)
        normalized.append(q)
    return s.Matrix.hstack(*normalized), steps


def polynomial(v):
    return sum(v[i] * X**i for i in range(len(v)))


def expanded(key, r, level, p):
    def task(prompt, value, equation, steps, *, kind="scalar", context=None, used=(), choices=(), mistake=""):
        return p(key, prompt, value, equation, "Identify the objects and apply the stated principle.",
                 "Write the defining equation before substituting numbers.", steps, mistake,
                 kind=kind, context=context, used=used, choices=choices)

    a, b, c = [nonzero(r) for _ in range(3)]
    if key == "wide_solve":
        n = r.choice([4, 5])
        rank = n - r.choice([2, 3])
        m = r.choice([n - 1, n + 1])
        A = rank_matrix(r, m, n, rank)
        x0 = s.Matrix([r.randint(-2, 2) for _ in range(n)])
        rhs = A * x0
        R, steps = elimination(A.row_join(rhs))
        solution, params = A.gauss_jordan_solve(rhs)
        solution = solution.subs(dict(zip(params, [T, s.Symbol("u"), s.Symbol("v")])))
        steps += [f"There are {rank} pivot variables and {n-rank} free variables.",
                  f"Assign independent parameters to the free variables and read off {M(solution)}."]
        return "", [task(f"Solve the rectangular system with augmented matrix {M(A.row_join(rhs))}. Give all {n} components using independent parameters t, u, v as needed.",
                         solution, "Row operations preserve the solution set. Each nonpivot variable needs an independent parameter.",
                         steps, kind="affine", context=(A, rhs), used=("rref", "classify"),
                         mistake="A particular solution or a family with too few independent parameters is incomplete.")]

    if key == "inverse_full":
        n = r.choice([2, 3])
        A = invertible(r, n) * s.diag(a, *([1] * (n-1)))
        _, steps = elimination(A.row_join(s.eye(n)))
        return "", [task(f"Find the complete inverse of {M(A)} using $[A\\mid I]$.", A.inv(),
                         "$[A\\mid I]\\longrightarrow[I\\mid A^{-1}]$.", steps,
                         kind="matrix", used=("rref",), mistake="Apply every row operation to both blocks.")]

    if key == "interpolation_setup":
        xs = r.sample(range(-3, 4), 3)
        coeff = s.Matrix([a, b, c])
        V = s.Matrix([[x*x, x, 1] for x in xs])
        rhs = V * coeff
        points = ", ".join(M(s.Tuple(x, y)) for x, y in zip(xs, rhs))
        return f"A quadratic $y=ax^2+bx+c$ passes through {points}.", [
            task("Build the augmented matrix for the unknowns in the order a,b,c.", V.row_join(rhs),
                 "Each point contributes the equation $a x_i^2+b x_i+c=y_i$.",
                 [f"For each point, use the row $(x_i^2,x_i,1\\mid y_i)$. The matrix is {M(V.row_join(rhs))}."], kind="matrix"),
            task("Find the coefficients a,b,c in that order.", coeff, "$V(a,b,c)^T=y$.",
                 elimination(V.row_join(rhs))[1], kind="vector", used=("solve",))]

    if key == "trace_products":
        A = s.Matrix(2, 3, [r.randint(-3, 3) for _ in range(6)])
        B = s.Matrix(3, 2, [r.randint(-3, 3) for _ in range(6)])
        j = r.randrange(2)
        return f"Let $A={L(A)}$ and $B={L(B)}$.", [
            task(f"Find entry (1,{j+1}) of AB.", (A*B)[0,j], "$(AB)_{ij}=\\sum_k A_{ik}B_{kj}$.",
                 [f"Dot row 1 of A with column {j+1} of B to obtain {M((A*B)[0,j])}."], used=("matrix",)),
            task(f"Find $\\operatorname{{tr}}(({a})AA^T)$.", a*s.trace(A*A.T),
                 "$\\operatorname{tr}(AA^T)=\\sum_{ij}a_{ij}^2$.",
                 [f"Sum the squares of the entries: {M(s.trace(A*A.T))}.", f"Multiply by {a}."], used=("matrix",))]

    if key == "matrix_equation":
        B, C = invertible(r, 2), invertible(r, 2)
        if r.randrange(2):
            ans = B.inv().T - a*s.eye(2)
            return "", [task(f"Solve $(A^T+({a})I)^{{-1}}={L(B)}$ for A.", ans,
                             "Invert both sides, isolate the transpose, then transpose.",
                             [f"$A^T+({a})I={L(B.inv())}$.", f"Thus $A={L(ans)}$."], kind="matrix", used=("inverse", "matrix"))]
        D = invertible(r, 2)
        ans = a*D*C*B.inv()
        return "", [task(f"Given $B={L(B)}, C={L(C)}, D={L(D)}$, solve $(({a})B^{{-1}}A^{{-1}}D)^{{-1}}=C$ for A.",
                         ans, "$(XYZ)^{-1}=Z^{-1}Y^{-1}X^{-1}$; preserve multiplication order.",
                         [f"Inverting the product gives $D^{{-1}}AB/({a})=C$.", f"Multiply on the left by D and on the right by $B^{{-1}}$: $A={L(ans)}$."],
                         kind="matrix", used=("inverse", "matrix"), mistake="Matrix factors generally cannot be reordered.")]

    if key == "matrix_structure":
        mode = r.randrange(3)
        if mode < 2:
            A = s.Matrix([[X, a, b], [s.Symbol("t"), 0, c], [s.Symbol("u"), s.Symbol("v"), 0]])
            sign = 1 if mode == 0 else -1
            ans = s.Matrix([a*sign, b*sign, c*sign])
            return f"The matrix {M(A)} must be {'symmetric' if mode==0 else 'skew-symmetric'}.", [task(f"Choose t,u,v (in that order). {'Also state the required x in part 2.' if mode else 'The diagonal x is unrestricted.'}",
                             ans, "$A^T=A$ for symmetry; $A^T=-A$ for skew-symmetry.",
                             ["Compare each pair of off-diagonal entries.", f"This gives {M(ans)}."], kind="vector"),
                         *([task("What must the diagonal parameter x equal?", 0, "$a_{ii}=-a_{ii}$ over the reals.", ["Every skew-symmetric diagonal entry is zero."])] if mode else [])]
        B = s.Matrix([[a, 1], [0, b]])
        A = s.Matrix([[a, X], [0, b]])
        # Choose distinct diagonal entries to ensure a unique answer.
        if a == b:
            b = a+1
            B[1,1] = A[1,1] = b
        return "", [task(f"For which x do $A={L(A)}$ and $B={L(B)}$ commute?", 1,
                         "$AB=BA$.", [f"Compare entry (1,2): ${a}+({b})x=({a})x+({b})$, hence $x=1$."], used=("matrix",))]

    if key == "det_reduction":
        n = r.choice([4, 5])
        U = s.diag(*[nonzero(r) for _ in range(n)])
        for i in range(n):
            for j in range(i+1, n):
                U[i,j] = r.randint(-2,2)
        A = U.copy()
        A[n-1,:] += a*A[0,:]
        A.row_swap(0,1)
        return "", [task(f"Compute the determinant of {M(A)} efficiently.", A.det(),
                         "Row addition preserves determinant; a row swap negates it; a triangular determinant is its diagonal product.",
                         [f"Swap rows 1 and 2, then subtract {a} times row 1 from row {n}.",
                          f"The resulting upper triangular matrix is {M(U)}.", f"Its diagonal product is {U.det()}; undo the one swap to obtain {-U.det()}."], used=("determinant", "elementary"))]

    if key == "eigenspace_full":
        P = invertible(r, 3)
        lam = a
        other = a+r.choice([1,2,3])
        A = P*s.diag(lam, lam, other)*P.inv()
        N = A-lam*s.eye(3)
        basis = s.Matrix.hstack(*N.nullspace())
        return "", [task(f"Find a basis for the entire eigenspace of $A={L(A)}$ for $\\lambda={lam}$.", basis,
                         "$E_\\lambda=\\ker(A-\\lambda I)$.",
                         elimination(N)[1]+[f"There are two free variables. A basis is {M(basis)}; one eigenvector alone would not span this eigenspace."],
                         kind="basis", used=("eigenvector", "fundamental"))]

    if key == "complex_eigen":
        A = s.Matrix([[a,-b],[b,a]])
        v = s.Matrix([1,-s.I])
        return "", [task(f"Find the eigenvalue associated with $v={L(v)}$ for $A={L(A)}$.", a+b*s.I,
                         "$Av=\\lambda v$ also holds over the complex numbers.",
                         [f"The product is {M(A*v)}.", f"Its first coordinate gives $\\lambda={L(a+b*s.I)}$. Check the second coordinate too."], used=("complex", "matrix"))]

    if key == "reverse_interpolate":
        P = s.Matrix([a,b,c])
        Q = s.Matrix([r.randint(-5,5) for _ in range(3)])
        t = s.Rational(1,r.choice([2,3,4,5]))
        R = P+t*(Q-P)
        return "", [task(f"The point {M(R)} is {M(t)} of the way from {M(P)} to Q. Find Q.", Q,
                         "$R=P+t(Q-P)$, so $Q=P+(R-P)/t$.",
                         [f"Subtract the starting point to get {M(R-P)}.", f"Divide this displacement by {M(t)}, then add P: {M(Q)}."],
                         kind="vector", used=("interpolate",))]

    if key == "dot_reasoning":
        u = s.Matrix([a,b,c]); v = s.Matrix([b,c,a])
        return "", [task(f"You know $\\|u\\|^2={u.dot(u)}, \\|v\\|^2={v.dot(v)}$, and $\\|u+v\\|^2={(u+v).dot(u+v)}$. Find $u\\cdot v$.",
                         u.dot(v), "$\\|u+v\\|^2=\\|u\\|^2+2u\\cdot v+\\|v\\|^2$.",
                         [f"Subtract the two squared norms and divide by 2 to get {u.dot(v)}."], used=("dot",))]

    if key == "cross_reasoning":
        d = nonzero(r)
        coeff = a*d-b*c
        return "", [task(f"Find the scalar k such that $(({a})u+({b})v)\\times(({c})u+({d})v)=k(u\\times v)$ for all u,v in $\\mathbb R^3$.",
                         coeff, "$u\\times u=v\\times v=0$ and $v\\times u=-u\\times v$.",
                         ["Distribute the cross product into four terms.", f"The mixed terms have coefficient $({a})({d})-({b})({c})={coeff}$."], used=("cross",))]

    if key == "orth_decompose":
        v = s.Matrix([a,b,c]); u = s.Matrix([b,c,a+1])
        parallel = u.dot(v)/v.dot(v)*v
        perpendicular = u-parallel
        return f"Decompose $u={L(u)}$ relative to the line spanned by $v={L(v)}$.", [
            task("Find the component parallel to the line.", parallel, "$p=(u\\cdot v)v/(v\\cdot v)$.",
                 [f"The scalar coefficient is {M(u.dot(v)/v.dot(v))}.", f"The parallel component is {M(parallel)}."], kind="vector", used=("projection",)),
            task("Find the component perpendicular to the line.", perpendicular, "$r=u-p$ and $r\\cdot v=0$.",
                 [f"Subtract the parallel component to get {M(perpendicular)}.", "Check that its dot product with v is zero."], kind="vector", used=("projection",))]

    if key == "nearest_point":
        n = r.choice([2,3]); normal = s.Matrix([nonzero(r) for _ in range(n)])
        point = s.Matrix([r.randint(-4,4) for _ in range(n)])
        d = r.randint(-3,3)
        foot = point-(normal.dot(point)-d)/normal.dot(normal)*normal
        return "", [task(f"Find the point on the {'line' if n==2 else 'plane'} $n\\cdot x={d}$ closest to {M(point)}, where $n={L(normal)}$.",
                         foot, "$q=p-\\frac{n\\cdot p-d}{n\\cdot n}n$.",
                         ["The shortest displacement is parallel to the normal.", f"The normal coefficient is {M((normal.dot(point)-d)/normal.dot(normal))}.",
                          f"Subtract it to obtain {M(foot)}. Its dot product with n is {d}."], kind="vector", used=("projection", "plane"))]

    if key == "axioms_full":
        scale = r.randint(2,5)
        u = s.Matrix([a,r.randint(1,4)]); v = s.Matrix([b,r.randint(1,4)])
        identity = s.Matrix([-c,s.Rational(1,scale)])
        inverse = s.Matrix([-a-2*c,1/(scale**2*u[1])])
        header = (f"On $V=\\{{(x,y):y>0\\}}$, define $(x,y)\\oplus(z,w)=(x+z+({c}),{scale}yw)$ "
                  "and ordinary scalar multiplication $k\\odot(x,y)=(kx,ky)$.")
        return header, [
            task(f"Compute {M(u)} $\\oplus$ {M(v)}.", s.Matrix([u[0]+v[0]+c,scale*u[1]*v[1]]),
                 "Use the supplied operation, not coordinatewise addition.", ["Add the first coordinates and the shift; multiply the second coordinates and the scale."], kind="vector"),
            task("Find the additive identity for this addition.", identity, "$u\\oplus e=u$.",
                 [f"Solve $x+e_1+({c})=x$ and ${scale}y e_2=y$: $e={L(identity)}$."], kind="vector"),
            task(f"Find the additive inverse of {M(u)} for this addition.", inverse, "$u\\oplus w=e$.",
                 [f"Set the sum equal to {M(identity)}, not the ordinary zero pair.", f"Solving gives {M(inverse)}."], kind="vector"),
            task("Does this structure form a real vector space with the stated scalar multiplication?", "No",
                 "Scalar multiplication must map every real scalar and member of V back into V.",
                 ["Multiplication by zero produces a second coordinate of zero, outside V. Negative scalars also violate closure."],
                 kind="text", choices=["Yes", "No"], mistake="Having an additive identity is not enough to satisfy every vector-space axiom.")]

    if key == "closure_reasoning":
        mode = r.randrange(4)
        prompts = [f"Polynomials of degree at most 2 with $p({a})=0$.",
                   "Real square matrices with trace zero.",
                   "Real 2 by 2 matrices for which a fixed nonzero vector v is an eigenvector (its eigenvalue may depend on the matrix).",
                   "Polynomials with coefficient product $c_0c_1c_2\\leq0$."]
        ans = "Both addition and scalar multiplication" if mode<3 else "Neither addition nor scalar multiplication"
        reasons = ["Evaluation is linear: a linear combination of zero evaluations is still zero.",
                   "Trace is linear: $\\operatorname{tr}(aA+bB)=a\\operatorname{tr}A+b\\operatorname{tr}B=0$.",
                   "If $Av=av$ and $Bv=bv$, then $(A+B)v=(a+b)v$ and $(cA)v=(ca)v$. Zero eigenvalues are permitted.",
                   "The coefficient triples (-1,2,2) and (2,-1,2) satisfy the condition but their sum (1,1,4) does not. Multiplication of (1,1,-1) by -1 also violates it."]
        choices = ["Both addition and scalar multiplication", "Addition only", "Scalar multiplication only", "Neither addition nor scalar multiplication"]
        return "", [task(f"Under the usual operations, which closure properties hold? {prompts[mode]}", ans,
                         "Check arbitrary sums and arbitrary real scalar multiples separately.", [reasons[mode]],
                         kind="text", choices=choices, used=("subspace",), mistake="A few successful examples cannot prove closure; a single counterexample can disprove it.")]

    if key == "dependence_relation":
        U = invertible(r,4)[:, :2]
        w = a*U[:,0]+b*U[:,1]
        A = U.row_join(w)
        return f"The columns of $A={L(A)}$ are $v_1,v_2,v_3$.", [
            task("Find coefficients c1,c2 such that $v_3=c_1v_1+c_2v_2$.", s.Matrix([a,b]), "$[v_1\\ v_2]c=v_3$.",
                 elimination(U.row_join(w))[1]+[f"Thus $v_3=({a})v_1+({b})v_2$."], kind="vector", used=("solve",)),
            task("Give one nonzero coefficient vector c satisfying $Ac=0$.", s.Matrix([-a,-b,1]),
                 "A nontrivial zero linear combination proves dependence.",
                 [f"Move every term to one side: $({-a})v_1+({-b})v_2+v_3=0$."], kind="eigenvector", context=A, used=("independent",))]

    if key == "basis_extend":
        n = r.choice([3,4]); k = r.choice([1,2])
        U = invertible(r,n)[:, :k]
        extra = s.zeros(n,0)
        steps = []
        current = U
        for i in range(n):
            e = s.eye(n)[:,i]
            if current.row_join(e).rank() > current.cols:
                current = current.row_join(e); extra = extra.row_join(e)
                steps.append(f"Add {M(e)} because it raises the rank to {current.cols}.")
            if current.cols == n: break
        return "", [task(f"Extend the independent columns of {M(U)} to a basis for $\\mathbb R^{n}$. Enter only the {n-k} additional vectors.",
                         extra, "Add vectors outside the current span until there are n independent vectors.",
                         steps, kind="basis_extension", context=U, used=("independent", "dimension"),
                         mistake="The additional vectors must be independent of the supplied vectors as well as of one another.")]

    if key == "basis_extract":
        U = invertible(r,4)[:, :2]
        columns = [U[:,0], a*U[:,0]+b*U[:,1], U[:,1], c*U[:,0]-U[:,1]]
        r.shuffle(columns); A = s.Matrix.hstack(*columns)
        piv = A.rref()[1]; basis = A[:,list(piv)]
        j = next(j for j in range(4) if j not in piv)
        coeff = basis.gauss_jordan_solve(A[:,j])[0]
        return f"Consider the four columns $v_1,\\ldots,v_4$ of {M(A)}.", [
            task("Select a subset of these original vectors that is a basis for their span.", basis,
                 "Pivot columns of the original matrix form a basis for its column space.",
                 [f"The pivot columns are {', '.join(str(i+1) for i in piv)}. Select those columns from the original matrix."],
                 kind="basis_subset", context=A, used=("fundamental",)),
            task(f"Using the specific ordered basis {M(basis)}, express $v_{j+1}$ by its coefficient vector.", coeff,
                 "$Bc=v_j$.", elimination(basis.row_join(A[:,j]))[1], kind="vector", used=("coordinates",))]

    if key == "coordinates_reverse":
        matrix_mode = bool(r.randrange(2)); n = 4 if matrix_mode else 3
        B = invertible(r,n); coeff = s.Matrix([r.randint(-3,3) for _ in range(n)])
        value = B*coeff
        if matrix_mode:
            objects = [s.Matrix(2,2,list(B[:,j])) for j in range(n)]
            result = s.Matrix(2,2,list(value)); kind="matrix"
        else:
            objects = [polynomial(B[:,j]) for j in range(n)]
            result = polynomial(value); kind="scalar"
        return "", [task(f"The ordered basis is {', '.join(map(M,objects))}. Reconstruct the {'matrix' if matrix_mode else 'polynomial'} whose coordinate vector is {M(coeff)}.",
                         result, "$v=\\sum_j c_j b_j$.",
                         [f"Form the weighted sum using the coordinate entries in order.", f"The result is {M(result)}."], kind=kind, used=("coordinates",))]

    if key == "dimension_structure":
        n=r.randint(2,9); mode=r.randrange(5)
        names=["diagonal", "symmetric", "skew-symmetric", "zero-diagonal", "trace-zero"]
        values=[n,n*(n+1)//2,n*(n-1)//2,n*(n-1),n*n-1]
        reasoning=["Only n diagonal entries are free.", "Choose n diagonal entries and one entry for each off-diagonal symmetric pair.",
                   "The diagonal is forced to zero. Choose one entry for each off-diagonal pair.",
                   "Every off-diagonal entry is free and every diagonal entry is zero.",
                   "There is one independent linear constraint on the n squared entries."]
        return "", [task(f"Find the dimension of the real vector space of {names[mode]} {n} by {n} matrices.", values[mode],
                         "Dimension counts independent parameters, not entries written in the matrix.", [reasoning[mode], f"The dimension is {values[mode]}."], used=("dimension",))]

    if key == "fundamental_rect":
        m,n=r.choice([(3,4),(4,5),(5,3),(2,5)]); rank=r.randint(1,min(m,n)-1)
        A=rank_matrix(r,m,n,rank); R,piv=A.rref()
        which=r.choice(["column","row","null"])
        vectors={"column":A.columnspace,"row":A.rowspace,"null":A.nullspace}[which]()
        vectors=[v.T if v.rows==1 else v for v in vectors]; B=s.Matrix.hstack(*vectors)
        detail={"column":"Use the pivot columns of the ORIGINAL matrix, not its RREF.",
                "row":"Use the nonzero rows of the RREF.", "null":"Solve Ax=0 with one independent parameter per nonpivot column."}[which]
        return f"Let $A={L(A)}$.", [
            task(f"Find a basis for the {which} space.", B, "Row reduction reveals pivots, dependencies, and homogeneous solution parameters.",
                 [f"The RREF is {M(R)}.", detail, f"One basis is given by the columns of {M(B)}."], kind="basis", used=("rref",)),
            task("Find rank(A), nullity(A) in that order.", s.Matrix([rank,n-rank]), "$\\operatorname{rank}A+\\operatorname{nullity}A=n$.",
                 [f"There are {rank} pivots and {n-rank} free variable columns."], kind="vector", used=("dimension",))]

    if key == "gram_full":
        n,k=r.choice([(3,3),(4,3),(4,4)])
        # Dense enough to require every projection, small enough for exact hand work.
        base=s.eye(n)
        base[:,0]=s.ones(n,1)
        U=base[:,:k]
        for j in range(1,k): U[:,j] += r.choice([-1,1])*U[:,j-1]
        U=r.choice([-1,1])*U
        i=r.randrange(n); U[i,:] *= r.choice([-1,1])
        Q,steps=gram_schmidt(U)
        return "", [task(f"Apply the full Gram–Schmidt process to the {k} columns of {M(U)}. Give an orthonormal basis for their span (one vector per semicolon).",
                         Q, "$w_j=u_j-\\sum_{i<j}\\frac{u_j\\cdot w_i}{w_i\\cdot w_i}w_i$, then $q_j=w_j/\\|w_j\\|$.",
                         steps, kind="orthonormal", used=("gram", "projection"),
                         mistake="At the third and later steps, subtract projections onto EVERY earlier orthogonal direction.")]

    if key == "projection_full":
        n=r.choice([3,4]); U=s.eye(n)[:,:2]; U[n-1,0]=a; U[n-1,1]=b
        # The spanning vectors need not be orthogonal.
        target=s.Matrix([r.randint(-4,4) for _ in range(n)])
        coeff=(U.T*U).inv()*U.T*target; projected=U*coeff; residual=target-projected
        return f"Let W be spanned by the columns of {M(U)}, and let $v={L(target)}$.", [
            task("Find the complete projection $\\operatorname{proj}_Wv$.", projected,
                 "$U^T(v-Uc)=0$, so $(U^TU)c=U^Tv$ and $p=Uc$.",
                 ["The columns are not orthogonal, so do not simply sum the two single-vector projections.",
                  f"Solve ${L(U.T*U)}c={L(U.T*target)}$ to get {M(coeff)}.", f"Then $p=Uc={L(projected)}$."],
                 kind="vector", used=("projection", "solve")),
            task("Find the component perpendicular to W.", residual,
                 "$v=p+r$, where $r\\perp W$.",
                 [f"Subtract p from v to obtain {M(residual)}.", "Verify the residual has zero dot product with EACH spanning vector."],
                 kind="vector", used=("projection",))]
    raise KeyError(key)
