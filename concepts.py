"""Original, short recognition questions based on core textbook definitions."""
import sympy as s

from answers import math as M


# Each item has a prompt, a correct choice, distractors, and a short explanation.
DEFINITIONS = {
    "quick_homogeneous": (
        r"A homogeneous system has the form $Ax=0$.",
        "Look at the right-hand side.",
        (
            (r"What makes a linear system $Ax=b$ homogeneous?", r"$b=0$",
             (r"$A=0$", r"$b\ne 0$", "$A$ is square"), "Homogeneous means every right-hand-side entry is zero."),
            (r"Which solution does every homogeneous system $Ax=0$ have?", r"$x=0$",
             ("Exactly one nonzero solution", "No solution", "Every vector is a solution"),
             r"Multiplying any coefficient matrix by the zero vector gives $A0=0$."),
            ("What does it mean for a solution of a homogeneous system to be nontrivial?", "The solution vector is nonzero",
             ("There is only one solution", "Every variable is nonzero", "The constant column contains a nonzero entry"),
             "One nonzero component is enough to make a solution vector nontrivial."),
        ),
    ),
    "quick_pivots": (
        "A pivot column contains a leading 1 in RREF. A nonpivot variable column corresponds to a free variable.",
        "Check which variable columns have pivots.",
        (
            ("A variable column has no pivot in a consistent system. What kind of variable is it?", "Free",
             ("Pivot", "Always zero", "Inconsistent"), "A free variable can be chosen before solving for the pivot variables."),
            (r"What does the augmented row $(0,0,0\mid 1)$ tell you?", "No solution",
             ("One solution", "Infinitely many solutions", "Exactly one free variable"), "That row stands for the impossible equation $0=1$."),
            ("A consistent system has a pivot in every variable column. How many solutions does it have?", "Exactly one",
             ("None", "Infinitely many", "One for each pivot"), "All variables are determined because there are no free variables."),
        ),
    ),
    "quick_inverse": (
        r"For a square matrix, $\det A\ne 0$ is equivalent to invertibility.",
        "Think about what an inverse requires.",
        (
            (r"A square matrix has $\det A=0$. What does this tell you?", "It is singular",
             ("Its inverse is the identity", "It is invertible", "Its transpose is the zero matrix"), "A square matrix is singular precisely when its determinant is zero."),
            ("Which product equals the identity whenever a square matrix A is invertible?", r"$AA^{-1}$",
             (r"$AA^T$", r"$A^2$", "$A+A^{-1}$"), "Multiplying a matrix by its inverse gives the identity."),
            (r"If $A$ is invertible, what are the solutions of $Ax=0$?", r"$x=0$ only",
             ("Every vector", "No solutions", "At least one nonzero vector"), r"Multiplying by $A^{-1}$ gives $x=0$."),
        ),
    ),
    "quick_normal": (
        "A normal vector is perpendicular to the directions lying in the plane.",
        "Picture a vector sticking out of the plane at a right angle.",
        (
            (r"In $ax+by+cz=d$, which vector is normal to the plane?", r"$(a,b,c)$",
             (r"$(d,d,d)$", r"$(a,b,d)$", r"$(1,1,1)$"), "The three coefficients are the entries of the vector dotted with the position vector."),
            ("If a direction vector lies along a plane, what is its dot product with the plane's normal?", "$0$",
             ("$1$", "The normal's length", "It depends on the plane's distance from the origin"),
             "A normal is perpendicular to every direction in the plane."),
            ("What happens when you multiply a plane's normal vector by a nonzero scalar?", "It remains a normal to the plane",
             ("It becomes tangent to the plane", "It becomes a unit vector", "It becomes a point on the plane"),
             "Scaling preserves perpendicularity."),
        ),
    ),
    "quick_span": (
        "The span of a set consists of all linear combinations of its vectors.",
        "Think about which vectors can be built from the given ones.",
        (
            (r"What does $\operatorname{span}\{u,v\}$ contain?", "All linear combinations of u and v",
             ("Only u and v", "Only their sum", "Only their unit vectors"), r"Both coefficients in $au+bv$ may be any real number."),
            ("Which vector belongs to the span of every set of vectors?", "The zero vector",
             ("Every unit vector", "Every vector in the ambient space", "Only the first vector"), "Choosing all coefficients zero gives the zero vector."),
            (r"If $w=2u-v$, what can you immediately conclude?", r"$w\in\operatorname{span}\{u,v\}$",
             ("u and v are orthogonal", "$w$ is a unit vector", "u and v are independent"), "The displayed expression is a linear combination."),
        ),
    ),
    "quick_subspace": (
        "A subspace contains zero and is closed under addition and scalar multiplication.",
        "Check zero and what happens when you combine members.",
        (
            ("Which fact by itself rules out a subset being a subspace?", "It does not contain the zero vector",
             ("It contains infinitely many vectors", "It equals the whole space", "It contains only the zero vector"),
             "Every subspace contains the same zero vector as the ambient space."),
            ("A subset contains zero and is closed under addition. What still needs to be checked?",
             "Closure under scalar multiplication", ("Every member has length 1", "Every pair is perpendicular", "It is finite"),
             "A subspace must contain every scalar multiple of each of its members."),
            (r"Which set is always a subspace?", r"The solutions of $Ax=0$",
             (r"The solutions of $Ax=b$ for $b\ne0$", "All unit vectors", "The vectors with strictly positive entries"),
             "Linear combinations of solutions to the homogeneous equation are still solutions."),
        ),
    ),
    "quick_basis": (
        "A basis is a linearly independent spanning set.",
        "A basis must cover the space without redundant vectors.",
        (
            ("Which two properties must a basis for a vector space have?", "Linear independence and spanning the space",
             ("Orthogonality and unit length", "Spanning and containing zero", "Unit length and equal components"),
             "Independence removes redundancy, and spanning ensures the set reaches every vector in the space."),
            ("A set spans the space but is linearly dependent. Can it be a basis?", "No",
             ("Yes, always", "Yes, if it contains zero"), "A linearly dependent spanning set has a redundant vector."),
            ("How many vectors are in a basis of a finite-dimensional vector space?", "Its dimension",
             ("One more than its dimension", "Its dimension squared", "The count depends on the chosen basis"),
             "The size of any basis defines the dimension."),
        ),
    ),
    "quick_rank": (
        r"For an $m\times n$ matrix, rank plus nullity equals $n$.",
        "Distinguish pivot variables from free variables.",
        (
            ("What does the nullity of a matrix count?", "The number of free variables in the homogeneous system",
             ("The number of pivot columns", "The number of zero entries", "The number of rows"),
             "Nullity is the dimension of the null space, one dimension for each free variable."),
            ("What does the rank of a matrix count in its RREF?", "Pivot columns",
             ("All columns", "Nonzero entries", "Free variables"), "Each pivot contributes one to the rank."),
            (r"Rank plus nullity equals which quantity for an $m\times n$ matrix?", "The number of columns",
             ("The number of rows", "The number of nonzero entries", "The number of pivots"),
             "Every column is either a pivot column or a nonpivot column."),
        ),
    ),
    "quick_eigenvector": (
        r"An eigenvector is a nonzero $v$ satisfying $Av=\lambda v$.",
        "Look for scaling and remember which vector must be nonzero.",
        (
            ("Which vector is excluded from being an eigenvector of every matrix?", "The zero vector",
             ("Every unit vector", "Every vector with a zero component", "Every standard basis vector"),
             "The zero vector satisfies the scaling equation for every scalar and is excluded by definition."),
            (r"If $Av=0$ and $v\ne0$, which eigenvalue corresponds to $v$?", "$0$",
             ("$1$", "$-1$", "There is no eigenvalue"), r"The equation is $Av=0v$, so zero is the associated eigenvalue."),
            ("If v is an eigenvector, what happens when you multiply it by a nonzero scalar?",
             "It remains an eigenvector for the same eigenvalue",
             ("The eigenvalue scales too", "The eigenvalue becomes zero", "It stops being an eigenvector"),
             r"Linearity gives $A(cv)=cAv=\lambda(cv)$."),
        ),
    ),
    "quick_diagonal": (
        r"A square matrix is diagonalizable exactly when it has a basis of eigenvectors.",
        "Think about the columns of the matrix that diagonalizes A.",
        (
            (r"To diagonalize an $n\times n$ matrix, what kind of vectors go in the columns of $P$?",
             "$n$ linearly independent eigenvectors", ("The eigenvalues", "$n$ arbitrary nonzero vectors", "The rows of A"),
             "The eigenvectors form a basis, making P invertible."),
            (r"In $A=PDP^{-1}$, what goes on the diagonal of $D$?", "Eigenvalues in the order of the eigenvectors in P",
             ("The lengths of the eigenvectors", "The pivots of P", "The diagonal entries of A in all cases"),
             "Each diagonal entry scales the eigenvector in the matching column of P."),
            (r"An $n\times n$ real matrix has $n$ distinct real eigenvalues. Is it diagonalizable over the reals?", "Yes",
             ("No", "Only if its determinant is zero", "Only if it is symmetric"),
             "Eigenvectors for distinct eigenvalues are linearly independent."),
        ),
    ),
    "quick_stochastic": (
        "With column-vector states, transition columns are nonnegative and each sums to 1.",
        "One column encodes every outcome from one current state.",
        (
            ("For a column-stochastic transition matrix, what does each column sum to?", "$1$",
             ("$0$", "The number of states", "The probability of the initial state"),
             "A column lists all next-state probabilities for one current state."),
            ("Can a column-stochastic matrix have a negative entry?", "No",
             ("Yes, if the column still sums to 1", "Yes, if it is on the diagonal"), "Each entry is a probability and must be nonnegative."),
            (r"If $Px=x$ for a state distribution $x$, what happens after one step?", "The state distribution is unchanged",
             ("All states become equally likely", "The state vector becomes zero", "A transition is impossible"),
             "Applying P leaves x fixed, which is what makes it a steady-state distribution."),
        ),
    ),
    "quick_conjugate": (
        r"For real $a,b$, $\overline{a+bi}=a-bi$.",
        "Reflect across the real axis.",
        (
            ("What changes sign when you conjugate a complex number?", "The imaginary part",
             ("The real part", "Both parts", "Its modulus"), "Conjugation reflects the imaginary coordinate across the real axis."),
            (r"What kind of number is $z+\bar z$?", "Always real",
             ("Always purely imaginary and nonzero", "Always zero", "Always equal to z"),
             r"The imaginary parts cancel, leaving $2\operatorname{Re}(z)$."),
            (r"What does $z\bar z$ equal?", r"$|z|^2$",
             (r"$|z|$", r"$2z$", "$0$ for every z"), r"The product is $(a+bi)(a-bi)=a^2+b^2$."),
        ),
    ),
}


DEFINITIONS.update({
    "quick_independence": (
        "Independence means the only coefficients giving a zero combination are all zero.",
        "Distinguish a zero vector from a zero coefficient.",
        (
            ("A set contains the zero vector. Can it be linearly independent?", "No",
             ("Yes, if the other vectors are nonzero", "Yes, if it spans", "Only in R3"),
             "Give the zero vector coefficient 1 and all other vectors coefficient 0 to obtain a nontrivial zero combination."),
            ("Four vectors lie in R3. What must be true?", "They are linearly dependent",
             ("They span R3", "They are orthogonal", "Every pair is dependent"),
             "There are more columns than rows, so the homogeneous coefficient system has a free variable."),
            ("Two nonzero vectors are dependent. What does that imply?", "One is a scalar multiple of the other",
             ("Their sum is zero", "Their dot product is zero", "Their lengths are equal"),
             "Solve a nontrivial relation au+bv=0 for either vector; neither coefficient can be zero in this case."),
            ("Three nonzero vectors are pairwise not scalar multiples. Are they necessarily independent?", "No",
             ("Yes", "Only if all have unit length"),
             "The vectors e1,e2,e1+e2 have no parallel pair but the third is the sum of the first two."),
            (r"You find $2v_1-v_2+3v_3=0$. What does this establish?", "The set is dependent",
             ("The set is independent", "Each vector is zero", "The vectors are orthogonal"),
             "The displayed coefficients are not all zero, which is a dependence witness."),
        ),
    ),
    "quick_coordinates": (
        r"The coordinate vector $[v]_B$ lists the coefficients in the unique expansion of v in the ordered basis B.",
        "The coordinate entries depend on the basis and its order.",
        (
            (r"If $[v]_B=(2,-1)$ and $B=(b_1,b_2)$, what is v?", r"$2b_1-b_2$",
             (r"$2b_2-b_1$", r"$b_1+2b_2$", "The vector (2,-1) in every space"),
             "Coordinates are weights multiplying the corresponding basis vectors."),
            ("What happens to coordinates when two basis vectors exchange positions?", "The corresponding coordinate entries exchange positions",
             ("The underlying vector changes", "All signs change", "Coordinates stay the same"),
             "The same weighted sum must be retained in the newly ordered basis."),
            ("Why does every vector have exactly one coordinate vector in a basis?", "Spanning gives existence; independence gives uniqueness",
             ("Every basis is orthonormal", "All bases are the standard basis", "Vectors always have unit length"),
             "Two distinct expansions would subtract to give a nontrivial dependence relation."),
            (r"The vector is a polynomial in $P_2$. How many entries does its coordinate vector have?", "Three",
             ("Two", "One", "Its degree"),
             "P2 has dimension 3, including the constant coefficient direction."),
        ),
    ),
    "quick_dimension": (
        "In an n-dimensional space, n independent vectors form a basis, and n spanning vectors form a basis.",
        "Count vectors and check which property is already given.",
        (
            ("A set of five vectors spans a five-dimensional space. Must it be a basis?", "Yes",
             ("No", "Only if it is orthogonal"),
             "A redundant vector could be removed, leaving fewer than five spanning vectors, which is impossible."),
            ("A set of three independent vectors is in a five-dimensional space. What can you do?", "Add two suitable vectors to obtain a basis",
             ("It is already a basis", "Add any two vectors", "Remove a vector to obtain a basis"),
             "Add a vector outside the current span twice. Arbitrary additions may be redundant."),
            ("A spanning set contains more vectors than the space's dimension. What can you do?", "Remove suitable redundant vectors to obtain a basis",
             ("Remove any vectors until the count matches", "It is already independent", "Every vector must be zero"),
             "Each removed vector must lie in the span of the remaining vectors."),
            ("What is the dimension of the zero vector space?", "Zero",
             ("One", "Undefined", "Infinite"),
             "Its basis is the empty set; the singleton containing zero is dependent."),
        ),
    ),
    "quick_projection": (
        r"An orthogonal decomposition is $v=p+r$ with $p\in W$ and r perpendicular to every vector in W.",
        "Identify which component lies in the subspace and which lies perpendicular to it.",
        (
            (r"If $p=\operatorname{proj}_Wv$, which vector is guaranteed perpendicular to W?", r"$v-p$",
             (r"$p$", r"$v+p$", r"$v$"),
             "The residual is what remains after removing the component in W."),
            ("Can you sum projections onto arbitrary nonorthogonal basis vectors to project onto their span?", "No",
             ("Yes", "Yes, if each is normalized"),
             "Independent directions can overlap. Use an orthogonal basis or solve the normal equations."),
            ("A basis vector has norm 4. What denominator belongs in its projection coefficient?", "16",
             ("4", "1", "8"),
             "Divide the dot product by the squared norm, not by the norm."),
            ("The projection onto W equals the original vector v. What follows?", "v belongs to W",
             ("v is perpendicular to W", "v must be zero", "W is the entire ambient space"),
             "Vectors already in the subspace have zero orthogonal residual."),
        ),
    ),
    "quick_axioms": (
        "The zero vector and additive inverse are determined by the specified operations. All vector-space axioms must hold.",
        "Use the defined addition and multiplication, even if their symbols look familiar.",
        (
            ("A set has a valid additive identity. Does this alone make it a vector space?", "No",
             ("Yes", "Yes, if it has infinitely many members"),
             "Closure and all other addition and scalar-multiplication axioms are still required."),
            ("Under nonstandard addition, must the additive identity be the ordinary zero tuple?", "No",
             ("Yes", "Only in R2"),
             "Find e by solving u plus e equals u using the new operation."),
            ("A subset is closed under addition. Is it automatically closed under all real scalar multiples?", "No",
             ("Yes", "Only if it is infinite"),
             "The nonnegative real numbers are closed under addition but not under multiplication by -1."),
            ("To disprove a claimed vector-space axiom, how many counterexamples are sufficient?", "One valid counterexample",
             ("Every vector must fail", "At least ten", "Counterexamples cannot disprove axioms"),
             "Axioms make universal assertions; one failure disproves the assertion."),
        ),
    ),
    "quick_eigenspace": (
        r"The eigenspace for lambda is the null space of $A-\lambda I$; its basis consists of independent eigenvectors.",
        "Distinguish one eigenvector, a full eigenspace, and a basis of all eigenvectors.",
        (
            ("Can an eigenspace contain the zero vector even though an eigenvector cannot be zero?", "Yes",
             ("No", "Only for eigenvalue zero"),
             "Every null space contains zero. The term eigenvector excludes it, but the eigenspace includes it."),
            ("An eigenvalue has a two-dimensional eigenspace. Is one nonzero eigenvector a basis for that eigenspace?", "No",
             ("Yes", "Only if the eigenvector has no zero entries"),
             "Two independent eigenvectors are needed to span a two-dimensional eigenspace."),
            ("A real 3 by 3 matrix has a repeated real eigenvalue. Is it necessarily not diagonalizable?", "No",
             ("Yes", "Only when its determinant is nonzero"),
             "A diagonal matrix can have repeated eigenvalues and still have three independent eigenvectors."),
            ("An eigenvalue's algebraic multiplicity is 3 but its eigenspace dimension is 2. Is the matrix diagonalizable?", "No",
             ("Yes", "Only after normalizing the eigenvectors"),
             "That eigenvalue does not provide enough independent eigenvectors to fill its multiplicity."),
        ),
    ),
})


def concept(key, random):
    if key == "quick_rref":
        return rref(random)
    if key == "quick_orthogonal":
        return orthogonality(random)
    rule, cue, variants = METHODS[key] if key in METHODS else DEFINITIONS[key]
    prompt, correct, distractors, explanation = random.choice(variants)
    return prompt, correct, distractors, rule, cue, explanation


def rref(random):
    a, b, c = random.sample([-3, -2, -1, 1, 2, 3], 3)
    pivot = random.choice([1, 2])
    correct = s.zeros(3, 4)
    correct[0, 0] = correct[1, pivot] = 1
    correct[0, 3], correct[1, 3] = a, b
    if pivot == 2:
        correct[0, 1] = c
    above = correct.copy()
    above[0, pivot] = c
    scaled = correct.copy()
    scaled[1, pivot] = c if c != 1 else -1
    zero_in_middle = correct[[0, 2, 1], :]
    return (
        "Which matrix is already in reduced row echelon form (RREF)?",
        M(correct), tuple(map(M, (above, scaled, zero_in_middle))),
        "Each nonzero row has a leading 1. Leading 1s move right as you go down, their columns are otherwise zero, and zero rows go last.",
        "Scan where each nonzero row starts and look both above and below its leading 1.",
        "The other choices have a nonzero entry above a leading 1, a leading entry other than 1, or a zero row ahead of a nonzero row.",
    )


def orthogonality(random):
    rule = r"In real Euclidean space, $u$ and $v$ are orthogonal exactly when $u\cdot v=0$."
    cue = "Recall which operation tests perpendicularity."
    if random.randrange(3) == 0:
        return (
            "Which condition means two real vectors are orthogonal?", r"$u\cdot v=0$",
            (r"$u+v=0$", r"$\|u\|=\|v\|$", r"$u\cdot v=1$"), rule, cue,
            "Perpendicular nonzero directions have zero dot product. The zero vector is also orthogonal to every vector by convention.",
        )
    if random.randrange(3) == 0:
        return (
            "Which vectors are orthogonal to the zero vector?", "Every vector",
            ("Only the zero vector", "Only unit vectors", "None"), rule, cue,
            "Every term in the dot product with the zero vector vanishes.",
        )
    a, b = random.sample([-3, -2, -1, 1, 2, 3], 2)
    target = s.Matrix([a, b])
    correct = s.Matrix([-b, a])
    return (
        f"Which vector is orthogonal to {M(target.T)}?",
        M(correct.T), tuple(M(v.T) for v in (target, correct + target, correct - target)), rule, cue,
        f"The selected vector's dot product is {M(target.dot(correct))}. The products cancel.",
    )

# Method prompts ask for the next decision with the arithmetic already supplied.
METHODS = {
    "step_gram": (
        r"Subtract projections onto the earlier orthogonal vectors. For an orthonormal basis, divide each nonzero residual by its norm.",
        "Keep track of which vectors are already orthogonal.",
        (
            (r"You have orthogonal nonzero vectors $w_1,w_2$ from the first two inputs. Before normalizing the third input $v_3$, what do you form?",
             r"$v_3-\operatorname{proj}_{w_1}v_3-\operatorname{proj}_{w_2}v_3$",
             (r"$v_3-\operatorname{proj}_{w_2}v_3$", r"$v_3-\operatorname{proj}_{v_3}w_1-\operatorname{proj}_{v_3}w_2$", r"$v_3+\operatorname{proj}_{w_1}v_3+\operatorname{proj}_{w_2}v_3$"),
             "Subtract both projections. Because the earlier directions are orthogonal to each other, each subtraction removes just its own component."),
            (r"At step 3 of Gram–Schmidt, subtracting the required projections gives the zero vector. What should you do to build a basis of the input span?",
             "Skip that residual and continue with the next input",
             ("Normalize the zero vector", "Add the original third vector to the basis", "Discard the entire basis"),
             "A zero residual means the third input is already in the span of the vectors kept so far."),
            (r"You have just formed a nonzero residual $w_2$ perpendicular to $w_1$. You need an orthonormal basis. What is the next step for $w_2$?",
             r"Set $q_2=w_2/\|w_2\|$",
             (r"Set $q_2=w_2/\|w_2\|^2$", r"Set $q_2=w_2/\|w_1\|$", r"Set $q_2=w_1+w_2$"),
             "The residual is already perpendicular to the first direction. Dividing by its own length makes it unit length."),
        ),
    ),
    "step_elimination": (
        "Use row operations on the entire augmented matrix. In Gauss–Jordan elimination, clear each pivot column above and below its leading 1.",
        "Identify the pivot and which entries still need to be cleared.",
        (
            (r"In an augmented matrix the first two rows begin $(1,-2\mid4)$ and $(0,1\mid3)$. Which operation clears the entry above the second pivot?",
             r"$R_1\gets R_1+2R_2$", (r"$R_1\gets R_1-2R_2$",r"$R_2\gets R_2+2R_1$",r"$R_1\gets 2R_1$"),
             "Add twice the second row to the entire first row. The second entry becomes zero, and the first pivot is preserved."),
            (r"Earlier pivot columns are clear. The next pivot column has entries $0,0,5,0$, with the $5$ in the next pivot row. What do you do next?",
             "Divide the entire pivot row by 5", ("Divide only the 5 by itself","Divide that entire column by 5","Add the zero row to the pivot row"),
             "Scale the pivot row, including the augmented entry, to turn its leading 5 into a leading 1."),
            (r"RREF gives $x_1+2x_3=4$ and $x_2-x_3=1$. How should you start writing the general solution?",
             r"Set $x_3=t$ and solve the two rows for $x_1,x_2$",
             (r"Set $x_1=t$ and $x_2=s$",r"Set $x_3=0$ permanently","Introduce one parameter for every variable"),
             "The third column has no pivot. Give its variable a free parameter and express both pivot variables in terms of it."),
        ),
    ),
    "step_spaces": (
        "The original pivot columns form a column-space basis. The nonzero RREF rows form a row-space basis. Solve the homogeneous system for the null space.",
        "Start by identifying which of the three spaces is requested.",
        (
            (r"You row-reduce $A$ and find pivots in columns 1 and 3. What is the next step to obtain a basis for $\operatorname{Col} A$?",
             "Take columns 1 and 3 of the original A", ("Take columns 1 and 3 of the RREF", "Take rows 1 and 3 of A", "Take the free-variable columns of A"),
             "Row reduction identifies independent column positions. Use the corresponding original columns so they belong to the original column space."),
            (r"The RREF of $A$ has two nonzero rows and one zero row. Where can you read off a basis for $\operatorname{Row} A$?",
             "From the two nonzero rows of the RREF", ("From any two rows of the original A","From the pivot columns of the RREF","From all three rows of the RREF"),
             "Row operations preserve the row space. The nonzero echelon rows are independent."),
            (r"You found two free variables in $Ax=0$. How do you extract a null-space basis from the general solution?",
             "Set each free parameter to 1 in turn with the other set to 0",
             ("Set both to 1 and use only that vector","Zero both and use the resulting vector","Copy the two corresponding columns of A"),
             "These two choices isolate the coefficient vectors of the independent free parameters."),
        ),
    ),
    "step_projection": (
        r"For an orthogonal basis, add the projections onto its directions. For an orthonormal basis, each coefficient is a dot product.",
        "Check whether the spanning vectors are orthogonal and whether they have unit length.",
        (
            (r"You need $\operatorname{proj}_W v$. The given basis of $W$ has two nonorthogonal vectors. What should you do before summing individual projections?",
             "Turn the basis into an orthogonal basis of the same span", ("Normalize each original basis vector independently","Project onto just the first vector","Add the two vectors and use only their sum"),
             "The sum-of-projections shortcut needs orthogonal directions. Gram–Schmidt produces them while preserving the span."),
            (r"You know $p=\operatorname{proj}_W v$. Which vector is the part of $v$ perpendicular to every vector in $W$?",
             r"$v-p$", (r"$v+p$",r"$p$",r"$v$"),
             "Subtract the component in W to obtain the residual in the orthogonal complement."),
            (r"The basis vector $w_1$ is orthogonal to the other basis vectors but has norm 3. Which coefficient multiplies $w_1$ in the projection?",
             r"$(v\cdot w_1)/9$", (r"$(v\cdot w_1)/3$",r"$v\cdot w_1$",r"$9(v\cdot w_1)$"),
             "For an orthogonal basis, divide by the squared norm of the vector whose coefficient you are finding."),
        ),
    ),
    "step_diagonal": (
        r"Find eigenvalues, obtain eigenvectors from $(A-\lambda I)v=0$, and match their columns in $P$ to the diagonal entries in $D$.",
        "Identify which pieces of the diagonalization you already have.",
        (
            (r"You found the characteristic polynomial has roots $2$ and $5$. What is the next step to find the eigenspace for $5$?",
             r"Find the null space of $A-5I$", (r"Find the column space of $A-5I$",r"Solve $Av=0$",r"Find the null space of $A-2I$"),
             r"The eigenvector equation $Av=5v$ becomes the homogeneous system $(A-5I)v=0$."),
            (r"A $3\times3$ matrix has eigenvalue $2$ twice and $5$ once. The eigenspace for $2$ is one-dimensional. What is the implication?",
             "It cannot be diagonalized", ("Use the same eigenvector twice in P","Use the zero vector as the missing column","It is automatically diagonalizable"),
             "There are at most two independent eigenvectors in total. The columns of P would need three."),
            (r"The columns of $P$ are eigenvectors for eigenvalues $5,2,5$ in that order. What diagonal should you use in $D$?",
             "$(5,2,5)$", ("$(2,5,5)$","$(5,5,2)$","$(2,5,2)$"),
             "The diagonal entry in position j matches column j of P. The product AP scales each column by its own eigenvalue."),
        ),
    ),
    "step_markov": (
        r"With column state vectors, one step is $Px$, and a steady state solves $Px=x$ with nonnegative entries summing to one.",
        "Decide whether the question asks for a finite-time state or a steady state.",
        (
            (r"A state vector $x_0$ is already given. You need the distribution exactly three steps later. Which expression should you evaluate?",
             r"$P^3x_0$", (r"$3Px_0$",r"$P^{-3}x_0$",r"$Px_0$"),
             "Apply the same transition matrix once per step."),
            (r"You have the transition matrix $P$ and want a steady-state probability vector. Which condition completes $(P-I)x=0$?",
             "Require nonnegative entries that sum to 1", ("Require every entry to equal 1","Require entries that sum to 0","Choose the zero vector"),
             "The null-space equation finds fixed vectors. A steady-state probability vector must also be a valid state distribution."),
            ("A transition table says 70% of people currently in state A stay in A and 30% go to B. With column states and order A, B, where does this information go?",
             "Column A, with 0.7 in row A and 0.3 in row B",
             ("Row A, with 0.7 in column A and 0.3 in column B","Column B, with 0.7 in row A and 0.3 in row B","Column A, with 0.3 in row A and 0.7 in row B"),
             "Each column corresponds to a current state. Its entries give the probabilities of the destination states."),
        ),
    ),
    "step_determinant": (
        "A swap negates the determinant, scaling a row scales it, and adding a multiple of a different row preserves it.",
        "Trace the effect of the stated operations in the direction they were applied.",
        (
            (r"You swapped two rows once, then used only row additions to obtain triangular $U$. How do you recover $\det A$?",
             r"Negate the product of the diagonal entries of $U$",
             (r"Use the product of the diagonal entries of $U$ as is", "Negate once for every row addition","Add the diagonal entries of U"),
             "The diagonal product is the determinant of U. Undo the sign change from the one swap."),
            (r"You doubled one row of $A$ on the way to triangular $U$, with no swaps or other scalings. How do you recover $\det A$?",
             r"Divide $\det U$ by 2", (r"Multiply $\det U$ by 2",r"Negate $\det U$",r"Use $\det U$ unchanged"),
             "Doubling the row doubled the determinant of the transformed matrix. Reverse that operation on the determinant."),
            ("You obtained an upper triangular matrix using only row additions. One diagonal entry is zero. What can you conclude?",
             "The original determinant is zero", ("The original determinant equals the sum of the remaining diagonal entries","The original determinant cannot be recovered","The original matrix is invertible"),
             "The triangular determinant is the product of the diagonal entries. Row additions preserve that value."),
        ),
    ),
    "step_complex_roots": (
        r"For $z^n=re^{i\theta}$, use radius $r^{1/n}$ and angles $(\theta+2k\pi)/n$ for $k=0,\ldots,n-1$.",
        "Handle the magnitude and angle separately.",
        (
            (r"You put the right-hand side of $z^3=w$ in polar form $w=re^{i\theta}$. What angles should you use for the roots?",
             r"$(\theta+2k\pi)/3$ for $k=0,1,2$", (r"$\theta/3+2k\pi$ for $k=0,1,2$",r"$3\theta+2k\pi$ for $k=0,1,2$",r"$\theta/3$ only"),
             "Add full turns before dividing the angle by 3. Dividing first and then adding full turns would give the same point repeatedly."),
            (r"You have the three root angles for $z^3=w$, and $|w|=8$. What radius do you pair with all three angles?",
             "$2$", ("$8$", "$24$", "$8/3$"),
             r"Cubing the modulus of a root gives the modulus of $w$. Since $2^3=8$, the radius is 2."),
            (r"You found one argument of a fourth root. How do you obtain the next distinct root angle going counterclockwise?",
             r"Add $\pi/2$", (r"Add $2\pi$",r"Divide the angle by 4 again",r"Add $\pi$"),
             r"The four roots are evenly spaced by $2\pi/4$ around their circle."),
        ),
    ),
}

METHODS.update({
    "step_basis": (
        "A basis must be independent and span the specified space. Basis extension preserves the supplied independent vectors.",
        "Ask whether you need to add vectors, remove redundancy, or test spanning.",
        (
            ("You have two independent vectors in R3. Which extra vector will complete a basis?", "Any vector outside their span",
             ("Any nonzero vector", "Their sum", "Twice the first vector"),
             "Being outside the span raises the rank from 2 to 3."),
            ("You need a basis chosen from the columns of A. After reducing A, which columns should you return?", "The pivot columns of the original A",
             ("The pivot columns of the RREF", "All original columns", "All rows of the RREF"),
             "Row reduction identifies dependencies but can change the column space itself."),
            ("You found a dependence relation with a nonzero coefficient on v3. How can it help reduce a spanning set?", "Solve for v3 and remove it while preserving the span",
             ("Remove every vector", "Conclude v3 is zero", "Normalize v3"),
             "The relation writes v3 using the remaining vectors, so it is redundant."),
            ("A proposed basis for P2 contains only two polynomials. What is the quickest conclusion?", "It cannot span P2",
             ("It is a basis if the polynomials differ", "It is automatically dependent", "Its vectors must be orthogonal"),
             "P2 has dimension 3, so every basis needs three vectors."),
        ),
    ),
    "step_dependence": (
        "A nonzero solution to Ac=0 is a dependence relation among A's columns.",
        "Identify which unknowns are coefficients and which vectors are columns.",
        (
            ("You want to show v3 is in span{v1,v2}. Which system should you solve?", r"$[v_1\ v_2]c=v_3$",
             (r"$[v_1\ v_2]c=0$", r"$[v_1\ v_2\ v_3]c=(1,1,1)^T$", "Take their lengths"),
             "The unknown coefficients multiply v1 and v2 to produce the target v3."),
            ("RREF shows a homogeneous coefficient system has a free variable. How do you obtain a dependence witness?", "Set one free variable to 1 and solve for the pivots",
             ("Set every coefficient to zero", "Delete the free column", "Conclude no solution exists"),
             "The free variable set to 1 guarantees a nonzero solution."),
            ("Four vectors in R3 have been placed in a 3 by 4 matrix. Is a determinant needed to prove dependence?", "No; there must be a free variable",
             ("Yes; compute a 4 by 4 determinant", "Yes; delete any column first", "No; all four vectors must be zero"),
             "There can be at most three pivots among four variable columns."),
        ),
    ),
    "step_inverse": (
        "Reverse factor order when inverting a product; apply row operations to both halves of an augmented inverse calculation.",
        "Track which side you multiply on.",
        (
            (r"You have $E_2E_1A=I$. Which expression gives A?", r"$E_1^{-1}E_2^{-1}$",
             (r"$E_2^{-1}E_1^{-1}$", r"$E_2E_1$", r"$E_1E_2$"),
             "A is the inverse of the product E2E1, so the order reverses."),
            (r"You have $BA=C$ with B invertible. How do you isolate A?", r"$A=B^{-1}C$",
             (r"$A=CB^{-1}$", r"$A=BC$", r"$A=C-B$"),
             "Multiply on the left to cancel the left-hand B."),
            (r"While reducing $[A\mid I]$, the coefficient block develops a zero row. What does that tell you?", "A is singular and has no inverse",
             ("Continue until the zero row becomes a pivot", "Only the right block needs reduction", "The inverse has a zero row"),
             "The left block cannot become I if it has fewer pivots than rows."),
        ),
    ),
})
