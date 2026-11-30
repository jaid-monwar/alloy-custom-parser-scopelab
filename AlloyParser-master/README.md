# AlloyParser

`AlloyParser` is an Java API built on top of
[Alloy](http://alloy.mit.edu/alloy/).  It implements a easy to use
Visitor Pattern to manipulate Alloy AST nodes.  The following tools
are built using `AlloyParser` API:

## mualloy

`mualloy` is a tool that supports mutation testing for Alloy models.
The tool is under mualloy package.

## alloyfl

`alloyfl` is a tool that helps localize faults in Alloy models given
tests.  The tool is under alloyfl package.

# Requirements:

* Supported Operating Systems
  - Linux (64 bit)
  - Mac OS X (64 bit)

* Tools
  - [Bash 4](http://tldp.org/LDP/abs/html/bashver4.html): Must be
    installed and accessible from `PATH`.
  - Java **17 or newer**, including `javac`, accessible from `PATH`.
  - Maven **3.9 or newer** for building and testing.
  - [Alloy 6.2.0](https://github.com/AlloyTools/org.alloytools.alloy/releases/tag/v6.2.0).
    Maven resolves `org.alloytools:org.alloytools.alloy.dist:6.2.0`.
    The same distribution is bundled as `lib/alloy.jar` for the Bash launchers.
    Alloy 6 loads its own native SAT solver libraries; the historical
    `sat-solvers/` binaries are no longer used.

## Temporal operators

The custom AST supports all ten temporal Boolean operators:

| Arity | Operators | Custom AST node |
| --- | --- | --- |
| Unary | `always`, `eventually`, `after`, `before`, `historically`, `once` | `UnaryFormula` |
| Binary | `until`, `releases`, `since`, `triggered` | `BinaryFormula` |

Alloy 6 parses and type checks the source. `ExprOrFormula.buildExpression`
dispatches the resulting Alloy nodes to the corresponding formula classes,
which retain the operator, Boolean type, operand order, parent links, and
source-node mappings. Temporal operators do not introduce extra `NOOP` wrappers.
The existing wrappers used by other mutation operators remain in place.

Using the existing formula classes keeps the visitor API stable:
`PrettyStringVisitor`, `CloneVisitor`, and `VoidVisitorAdapter` already know
how to print, clone, and traverse their operands. The printer's parentheses
preserve precedence and nesting. Binary temporal operators are noncommutative.
Separate `TEMPORAL` operator groups let the existing UOR/BOR replacement rules
replace temporal operators with other operators of the same arity without
mixing them with relational comparisons or multiplicity operators.

For example, `always ((some A) until (some B))` becomes a `UnaryFormula(ALWAYS)`
whose child is a `BinaryFormula(UNTIL)` with two `UnaryFormula(SOME)` operands.
`PrettyStringVisitor` prints it as `(always ((some A) until (some B)))`.
Alloy retains responsibility for temporal semantics, including past operators
at the initial state; the custom AST does not rewrite or evaluate them.

Temporal command scopes such as `1..4 steps` are also retained during printing.
The Alloy upgrade includes adapters for module names, assertion declarations,
SAT solver factories, and the standard source-span unsatisfiable-core API.

### Build, demonstration, and verification

Run from `AlloyParser-master`:

```bash
mvn clean verify
java -cp 'target/aparser-1.0.jar:lib/*' parser.PrettyPrintModel src/test/resources/temporal/operators.als
```

The demonstration parses a complete model containing all ten operators,
nested formulas, a fact, an assertion, and commands, constructs the custom AST,
and prints it using `PrettyStringVisitor`.

The regression suite checks each operator's node class, exact operator,
Boolean type, operand order, parent/child links, printing, reparsing, cloning,
visitor traversal, and rejection of non-Boolean operands. Solver checks compare
the original and printed/cloned formulas at every state of mutable traces
bounded to 1–4 states. Additional tests cover nested formulas, node mappings,
finite and unbounded command scopes, native MiniSat and proof-core integration,
and the existing benchmark corpus.

### Scope and legacy compatibility

This change implements the ten Boolean temporal operators. Mutable signatures
and fields (`var`), relational prime (`'`), and removal of existing `NOOP`
wrappers remain separate work. Mutable declarations currently raise an explicit
unsupported-feature exception so printing cannot silently discard `var`.
The top-level train-station and trash examples require these additional features
before they can pass through the complete custom-model pipeline. The expression
semantic tests retain mutable declarations in Alloy's context to verify the
temporal operators independently of custom declaration support.

Sixteen of the eighteen original benchmark models parse, print, and reparse
with Alloy 6. The historical `farmer.als` and `dijkstra.als` declare variables
with apostrophes, such as `s'` or `from'`; Alloy 6 reserves that syntax for prime.
These files and the historical fault metadata are preserved. The compatibility
tests explicitly verify that Alloy rejects those two files. To migrate a legacy
model, consistently rename those identifiers (for example, `s'` to `s_next`),
including any matching fault metadata. Prime expressions must not be renamed.

The bundled `lib/alloy.jar` comes from
[Maven Central](https://repo.maven.apache.org/maven2/org/alloytools/org.alloytools.alloy.dist/6.2.0/org.alloytools.alloy.dist-6.2.0.jar).
Its SHA-256 is
`6037cbeee0e8423c1c468447ed10f5fcf2f2743a2ffc39cb1c81f2905c0fdb9d`.
